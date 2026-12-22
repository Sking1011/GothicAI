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

function Initialize-RunnerSlot([string]$Slot) {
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
}

function Initialize-IslandSlot([string]$Slot) {
    # The remote phase can outlive a disconnected controller.
    $guard = [IO.File]::Open("$Slot.active", 'OpenOrCreate', 'ReadWrite', 'None')
    try {
        Initialize-RunnerSlot $Slot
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

# Local Windows jobs cooperate with both the SSH controller and its surviving phases.
function Get-RunnerRoot {
    if ($env:RYZEN_WIN_ROOT) { return [IO.Path]::GetFullPath($env:RYZEN_WIN_ROOT).TrimEnd('\') }
    if (Test-Path -LiteralPath 'D:\gothic-ai' -PathType Container) { return 'D:\gothic-ai' }
}

function Open-RunnerSlot([string]$RunnerRoot) {
    $pool = Join-Path $RunnerRoot 'island-pool'
    Assert-RunnerPath $pool $RunnerRoot
    [void][IO.Directory]::CreateDirectory($pool)
    foreach ($index in 1, 2) {
        $slot = Join-Path $pool "slot-$index"
        $lock = $null
        try {
            $lock = [IO.File]::Open("$slot.lock", 'OpenOrCreate', 'ReadWrite', 'None')
            $active = [IO.File]::Open("$slot.active", 'OpenOrCreate', 'ReadWrite', 'None')
        } catch [IO.IOException] {
            if ($lock) { $lock.Dispose() }
            continue
        }
        try {
            Initialize-RunnerSlot $slot
            return @{ Slot = $slot; Lock = $lock; Active = $active }
        } catch {
            $active.Dispose()
            $lock.Dispose()
            throw
        }
    }
    throw 'Ryzen: both build slots are busy (75)'
}

function Close-RunnerSlot($Lease) {
    if ($Lease) {
        $Lease.Active.Dispose()
        $Lease.Lock.Dispose()
    }
}

function Get-RunnerBuildDirectory([string]$Slot, [string]$Source, [string[]]$Options) {
    # Only called under the exclusive slot guard. CMake caches absolute paths and
    # options omitted on later invocations, including injected benchmark projects.
    Initialize-RunnerSlot $Slot
    $build = Join-Path $Slot 'build'
    $stamp = Join-Path $build '.runner-config'
    $key = @([IO.Path]::GetFullPath($Source)) + $Options -join "|"
    if (Test-Path -LiteralPath $build) {
        $bytes = 0L
        foreach ($file in (Get-RunnerFiles ([IO.DirectoryInfo]::new($build)))) { $bytes += $file.Length }
        $old = if (Test-Path -LiteralPath $stamp) { [IO.File]::ReadAllText($stamp) }
        # The previous island runner had only one configuration.
        else { "$(Join-Path $Slot 'source\OpenGothic')|-DCMAKE_BUILD_TYPE=RelWithDebInfo" }
        if ($bytes -gt 16GB -or $old -ne $key) {
            [Console]::Error.WriteLine("Ryzen: recycling $build ($bytes bytes)")
            Remove-Item -Force -Recurse -LiteralPath $build
        }
    }
    Assert-RunnerSpace $Slot
    [void][IO.Directory]::CreateDirectory($build)
    [IO.File]::WriteAllText($stamp, $key)
    return $build
}

function Get-RunnerCompilerFlags([string]$Slot) {
    $launcher = (Get-RunnerCompilerCache $Slot).Replace('\', '/')
    # Executables can inherit vulkan-1.lib without Tempest's private link directory.
    $env:LIB = "$(Join-Path $env:VULKAN_SDK 'Lib');$env:LIB"
    # Embedded debug info (/Z7) and no Jolt PCH or /Zi keep MSVC cacheable.
    @('-DCMAKE_POLICY_DEFAULT_CMP0141=NEW', '-DCMAKE_MSVC_DEBUG_INFORMATION_FORMAT=Embedded',
      '-DGENERATE_DEBUG_SYMBOLS=OFF', '-DCMAKE_DISABLE_PRECOMPILE_HEADERS=ON',
      "-DCMAKE_C_COMPILER_LAUNCHER=$launcher", "-DCMAKE_CXX_COMPILER_LAUNCHER=$launcher")
    $deps = 'D:\Games\GothicAI\OpenGothic\build\_deps'
    foreach ($dep in 'ixwebsocket', 'directxshadercompiler') {
        $path = "$deps\$dep-src"
        if (Test-Path -LiteralPath $path) {
            "-DFETCHCONTENT_SOURCE_DIR_$($dep.ToUpperInvariant())=$($path.Replace('\', '/'))"
        }
    }
}

function Copy-RunnerTarget([string]$Build, [string]$Target, [string]$Destination) {
    $bin = Join-Path $Build 'opengothic'
    [void][IO.Directory]::CreateDirectory($Destination)
    Copy-Item -LiteralPath "$bin\$Target.exe" -Destination $Destination -Force
    Copy-Item -Path "$bin\*.dll" -Destination $Destination -Force
    if ($Target -eq 'Gothic2Notr') {
        Copy-Item -LiteralPath "$bin\content-convert.exe" -Destination $Destination -Force
    }
}
