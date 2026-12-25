param([string]$Engine,[ValidateSet('Editor','Content','Game','Cook')][string]$Step)
$ErrorActionPreference='Stop'
$Project=Join-Path $PSScriptRoot 'Falls59.uproject'
$Dir="$Engine\Engine"
$V=Get-Content "$Dir\Build\Build.version" -Raw|ConvertFrom-Json
if ($V.MajorVersion -ne 5 -or $V.MinorVersion -ne 9) {throw 'Expected Unreal 5.9'}
if ($Step -in 'Editor','Game') {
    $Target=if ($Step -eq 'Editor') {'Falls59Editor'} else {'Falls59'}
    & "$Dir\Build\BatchFiles\Build.bat" $Target Win64 Development "-Project=$Project" -NoUBA -NoXGE -MaxParallelActions=4 -WaitMutex
} elseif ($Step -eq 'Content') {
    & "$Dir\Binaries\Win64\UnrealEditor-Cmd.exe" $Project -run=pythonscript "-script=$PSScriptRoot\BuildFalls.py" -Unattended -AllowCommandletRendering -RenderOffscreen -NoSound -NoSplash -dx12 -stdout -FullStdOutLogOutput
} else {
    & "$Dir\Build\BatchFiles\RunUAT.bat" BuildCookRun "-project=$Project" -noP4 -platform=Win64 -clientconfig=Development -nocompileeditor -skipbuild -cook -map=/Engine/Maps/Entry -stage -pak -unattended -utf8output
}
if ($LASTEXITCODE) {throw "$Step failed"}
