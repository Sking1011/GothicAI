param([Parameter(Mandatory=$true)][string]$Renderer,[Parameter(Mandatory=$true)][string]$World)
$ErrorActionPreference='Stop'
$source=(Resolve-Path $Renderer).Path
. "$source\scripts\windows\common.ps1"
Import-VsEnvironment (Find-VisualStudio)
$env:VULKAN_SDK=Find-VulkanSdk
$env:PATH="$env:VULKAN_SDK\Bin;$(Split-Path -Parent (Find-Git));$env:PATH"
$build="$PSScriptRoot\build"
$include=(Join-Path $PSScriptRoot 'Falls.cmake').Replace('\','/')
& cmake -S "$source\OpenGothic" -B $build -G Ninja -DCMAKE_BUILD_TYPE=Release "-DCMAKE_PROJECT_OpenGothic_INCLUDE=$include"
if ($LASTEXITCODE) {throw 'Failed to configure'}
& cmake --build $build --target FallsProbe --parallel 6
if ($LASTEXITCODE) {throw 'Failed to build'}
Copy-Item "$build\opengothic\FallsProbe.exe","$build\opengothic\*.dll" $PSScriptRoot
$streams="$PSScriptRoot\streams"
New-Item -ItemType Directory -Path "$streams\water-fields.d" -Force|Out-Null
foreach ($ext in 'flow','json','spray','surface') {Copy-Item "$World\waterfall-streams.$ext" $streams}
foreach ($ext in 'json','wvf') {Copy-Item "$World\water-fields.d\xardas_waterfall.$ext" "$streams\water-fields.d"}
Copy-Item "$build\island" $PSScriptRoot -Recurse -Force
