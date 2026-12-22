# Windows PowerShell 5.1. Only the two runner-owned slots may recycle a build.
function Assert-RunnerSpace([string]$Path) {
    $drive = [IO.DriveInfo]::new([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Path)))
    $system = [IO.DriveInfo]::new($env:SystemDrive)
    foreach ($disk in @($drive, $system)) {
        $reserve = if ($disk.Name -eq $drive.Name) { 20GB } else { 4GB }
        if ($disk.AvailableFreeSpace -lt $reserve) {
            throw "Ryzen: $($disk.Name) has $($disk.AvailableFreeSpace) bytes free, require $reserve"
        }
    }
}

function Assert-RunnerPath([string]$Path, [string]$Root) {
    $dir = [IO.DirectoryInfo]::new($Path)
    while ($dir) {
        if ($dir.Exists -and (($dir.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
                (Test-Path -LiteralPath (Join-Path $dir.FullName '.keep')))) {
            throw "Ryzen: protected directory $dir"
        }
        if ($dir.FullName -eq $Root) { return }
        $dir = $dir.Parent
    }
    throw "Ryzen: $Path outside runner root $Root"
}

function Get-RunnerFiles([IO.DirectoryInfo]$Directory) {
    if ($Directory.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw "Ryzen: refusing reparse point $Directory"
    }
    foreach ($item in $Directory.EnumerateFileSystemInfos()) {
        if ($item.Name -eq '.keep' -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            throw "Ryzen: protected entry $($item.FullName)"
        }
        if ($item -is [IO.DirectoryInfo]) {
            Get-RunnerFiles $item
        } else {
            $item
        }
    }
}

function Get-RunnerHashes([string]$Directory) {
    $files = @{}
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        foreach ($file in (Get-RunnerFiles ([IO.DirectoryInfo]::new($Directory)))) {
            $name = $file.FullName.Substring($Directory.Length + 1).Replace('\', '/')
            $stream = $file.OpenRead()
            try { $hash = $sha.ComputeHash($stream) } finally { $stream.Dispose() }
            $files[$name] = [BitConverter]::ToString($hash).Replace('-', '').ToLowerInvariant()
        }
    } finally { $sha.Dispose() }
    return $files
}

function Resolve-RunnerBase([string]$RunnerRoot, [string]$ExePath, [string]$GothicDir) {
    Assert-RunnerSpace $RunnerRoot
    $converter = Join-Path (Split-Path -Parent $ExePath) 'content-convert.exe'
    if (!(Test-Path -LiteralPath $converter -PathType Leaf)) { throw "Missing converter: $converter" }
    # Keep the runner's shared cache separate from the player's current pointers.
    # BaseStore owns fingerprint selection, .use leases and eviction.
    $env:OPENGOTHIC_BASE_CACHE = Join-Path $RunnerRoot 'base-cache'
    foreach ($key in 'OPENGOTHIC_BASE','OPENGOTHIC_BASE_FINGERPRINT','OPENGOTHIC_VIDEOS_FINGERPRINT','OPENGOTHIC_BASE_STORE') {
        Remove-Item "Env:$key" -ErrorAction SilentlyContinue
    }
    $selected = & $converter resolve $GothicDir
    if ($LASTEXITCODE -ne 0 -or !$selected) { throw "Ryzen: base resolution failed ($LASTEXITCODE)" }
    $selected = [IO.Path]::GetFullPath($selected.Trim())
    if ((Split-Path -Parent $selected) -ne $env:OPENGOTHIC_BASE_CACHE -or
        (Split-Path -Leaf $selected) -notmatch '^[a-f0-9]{64}$' -or
        !(Test-Path -LiteralPath (Join-Path $selected 'base.json') -PathType Leaf)) {
        throw "Ryzen: invalid converter result $selected"
    }
    return $selected
}

function Initialize-IslandSlot([string]$Slot) {
    $pool = Split-Path -Parent $Slot
    if ((Split-Path -Leaf $pool) -ne 'island-pool' -or (Split-Path -Leaf $Slot) -notmatch '^slot-[12]$') {
        throw "Ryzen: invalid slot $Slot"
    }
    Assert-RunnerPath $Slot (Split-Path -Parent $pool)
    $marker = Join-Path $Slot '.island-slot'
    if (!(Test-Path -LiteralPath $Slot)) {
        [void][IO.Directory]::CreateDirectory($Slot)
        [IO.File]::WriteAllText($marker, 'v1')
    }
    if (!(Test-Path -LiteralPath $marker -PathType Leaf) -or [IO.File]::ReadAllText($marker) -ne 'v1') {
        throw "Ryzen: unmanaged slot $Slot"
    }
    # The remote phase can outlive a disconnected controller.
    $guard = [IO.File]::Open("$Slot.active", 'OpenOrCreate', 'ReadWrite', 'None')
    try {
        $build = Join-Path $Slot 'build'
        if (Test-Path -LiteralPath $build) {
            $bytes = 0L
            foreach ($file in (Get-RunnerFiles ([IO.DirectoryInfo]::new($build)))) { $bytes += $file.Length }
            # Stale objects from deleted targets are never collected by Ninja.
            if ($bytes -gt 8GB) {
                [Console]::Error.WriteLine("Ryzen: recycling $build ($bytes bytes)")
                Remove-Item -Force -Recurse -LiteralPath $build
            }
        }
        Assert-RunnerSpace $Slot
        $source = Join-Path $Slot 'source'
        [void][IO.Directory]::CreateDirectory($source)
        # Re-read actual bytes after a branch change or interrupted tar upload.
        Get-RunnerHashes $source | ConvertTo-Json -Compress
    } finally { $guard.Dispose() }
}

function Get-RunnerCompilerCache([string]$Slot) {
    $pool = Split-Path -Parent $Slot
    $env:SCCACHE_DIR = Join-Path $pool 'sccache'
    $env:SCCACHE_CACHE_SIZE = '20G'
    $env:SCCACHE_BASEDIRS = "$pool\slot-1;$pool\slot-2"
    $package = 'sccache-v0.22.0-x86_64-pc-windows-msvc'
    $exe = Join-Path $pool "$package\sccache.exe"
    if (!(Test-Path -LiteralPath $exe -PathType Leaf)) {
        $tmp = Join-Path $pool ([guid]::NewGuid().ToString('N'))
        [void][IO.Directory]::CreateDirectory($tmp)
        try {
            $zip = Join-Path $tmp 'cache.zip'
            Invoke-WebRequest "https://github.com/mozilla/sccache/releases/download/v0.22.0/$package.zip" -UseBasicParsing -OutFile $zip
            if ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne '4a66f4175d9492f1b8912113713a4656521f90b9b3cd0189e2ce0f5ccd16ce7d') {
                throw 'Ryzen: sccache archive checksum mismatch'
            }
            Expand-Archive -LiteralPath $zip -DestinationPath $tmp
            try { [IO.Directory]::Move((Join-Path $tmp $package), (Join-Path $pool $package)) }
            catch [IO.IOException] { if (!(Test-Path -LiteralPath $exe)) { throw } }
        } finally { Remove-Item -Force -Recurse -LiteralPath $tmp }
    }
    if ((Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash -ne 'de23e22416b3c0eac52a99b4c67a9bf06fb06a0396127e0752bb8953aeac4d7d') {
        throw 'Ryzen: sccache executable checksum mismatch'
    }
    return $exe
}
