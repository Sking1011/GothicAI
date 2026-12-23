param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-zA-Z0-9_-]+$')][string]$Tag,
    [Parameter(Mandatory=$true)][ValidateSet('native','game')][string]$App,
    [Parameter(Mandatory=$true)][ValidateSet('empty','falls')][string]$Scene,
    [switch]$Capture
)
$ErrorActionPreference='Stop'
$root="$PSScriptRoot\$Tag"
if (Test-Path $root) {throw 'Use a fresh output directory'}
if ($App -eq 'native') {
    $wd="$PSScriptRoot\Native"
    $binary="$wd\FallsProbe.exe"
    $mode=if ($Capture) {'capture'} else {'timing'}
    $opts=@($Scene,$mode,$root)
} else {
    $wd="$PSScriptRoot\Falls59\Saved\StagedBuilds\Windows\Falls59\Binaries\Win64"
    $binary="$wd\Falls59.exe"
    $opts=@('-RenderOffscreen','-ForceRes','-ResX=1920','-ResY=1080','-unattended',
            '-NoVSync','-NoSound','-NoSplash','-NoP4','-NoLiveCoding','-NoCrashDialog',
            '-dx12','-stdout','-FullStdOutLogOutput',"-FallsOut=$root","-abslog=$root\unreal.log")
    if ($Capture) {$opts+='-CaptureFalls'}
    if ($Scene -eq 'empty') {$opts+='-EmptyFalls'}
}
if (!(Test-Path $binary)) {throw "Missing $binary"}
if ($root -match '\s') {throw 'Use a benchmark path without spaces'}
New-Item -ItemType Directory -Path $root | Out-Null
$info=@{app=$App;scene=$Scene;capture=$Capture.IsPresent;sha256=(Get-FileHash $binary).Hash}
$info|ConvertTo-Json|Set-Content "$root\run.json" -Encoding UTF8
$query='--query-gpu=timestamp,clocks.current.graphics,utilization.gpu,memory.used,temperature.gpu,power.draw'
$records=@(& nvidia-smi $query --format=csv,noheader,nounits)
$run=Start-Process -FilePath $binary -WorkingDirectory $wd -ArgumentList $opts -PassThru -NoNewWindow -RedirectStandardOutput "$root\stdout.log" -RedirectStandardError "$root\stderr.log"
$handle=$run.Handle
do {
    $records+=(& nvidia-smi $query --format=csv,noheader,nounits)
} while (!$run.WaitForExit(650))
$run.WaitForExit()
$records|Set-Content "$root\gpu.csv" -Encoding Ascii
if ($run.ExitCode -ne 0) {throw "Exit $($run.ExitCode)"}
$expected=if ($Capture) {1} else {2881}
if (@(Get-Content "$root\cadence.csv").Count -ne $expected) {throw 'Missing frames'}
if ($Capture) {
    foreach ($view in 'wide','close','side') {
        foreach ($i in 0,25) {
            if (!(Test-Path "$root\$view$i.png")) {throw "Missing $view$i"}
        }
    }
}
Write-Output "$Tag $App $Scene complete"
