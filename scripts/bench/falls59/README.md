# Waterfall benchmark for the island renderer and Unreal Engine 5.9

## How it works now

This opt-in experiment compares the marginal frame time and appearance of a twin waterfall. It runs outside normal game targets. Both probes render the same generated rock wall, lake and three pinhole cameras from [prepare.py](prepare.py). The control retains the wall, floor, water and lighting. Skip this directory to disable the experiment.

- [FallsProbe](Native/Falls.cpp) uses the engine's island services, the Vulkan renderer and the prepared Xardas ST-FLIP stream, including its flow field and impact particles. The procedural lake uses the island water material. No characters or original world geometry are loaded.
- [Falls59](Falls59/Source/Falls59/FallsMode.cpp) uses DX12 and independent meshes. Six curved translucent sheets have accelerating UV flow and two patches carry outward-moving foam. Fourteen [Niagara](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-niagara-effects-for-unreal-engine) systems emit impact spray. [BuildFalls.py](Falls59/BuildFalls.py) generates the materials and duplicates the engine's local lightweight fountain template. Keep the generated content and all binaries out of git.
- The active views are wide, close to the impact, and oblique along the pool. Both paths use offscreen 1920 × 1080 at full output scale, vertical FOV 67.5°, no AA, VSync, upscaling, ray tracing or GI. Each advances the scene at 60 simulation steps per second of **scene time**. The first 360 frames and 120 after each view change are warm-up. Measure actual elapsed time between frame starts, with up to two frames in flight. Captures have separate runs with no timing results.

### Reproduce

Use a fresh scratch copy of this directory without spaces, outside the installed game. Set the paths below to the checkout, engine installation and local world data containing the four waterfall-streams files and water-fields.d. Use Windows PowerShell, UE 5.9, Visual Studio with C++, CMake, Ninja, a Vulkan SDK, Python with NumPy and an idle NVIDIA GPU. On shared Windows machines hold the worktree lock with [RemoteWinLock](../../ryzen_win.py). Prepare the files before running the build steps.

```powershell
$ErrorActionPreference='Stop'
python prepare.py Falls59\Content\Bench
.\Native\Build.ps1 -Renderer $Renderer -World $World
foreach ($step in 'Editor','Content','Game','Cook') {
    .\Falls59\Build.ps1 -Engine $Engine -Step $step
}
foreach ($app in 'native','game') {
    foreach ($scene in 'falls','empty') {
        .\Pass.ps1 "image-$app-$scene" $app $scene -Capture
    }
}
$paths=@()
foreach ($repeat in 1,2,3) {
    $order=if ($repeat -eq 2) {'falls','empty'} else {'empty','falls'}
    foreach ($app in 'native','game') {
        foreach ($scene in $order) {
            $tag="time-$repeat-$app-$scene"
            .\Pass.ps1 $tag $app $scene
            $paths+=$tag
        }
    }
}
python series.py @paths
```

[Pass.ps1](Pass.ps1) checks process exit and frame counts. Inspect both captures of each view at 100% scale for gaps, spray, foam movement, visible lake and framing. Check the GPU is idle before and after each timing run. Reject incomplete runs, background jobs and wrong adapters. [series.py](series.py) verifies binary consistency per engine and 960 positive samples per view. Pass the twelve timing folders in launch order. For each view report median mean frame time, corresponding FPS, median paired time increase, median paired FPS loss, P95 of the full scene and the range of paired differences. FPS loss depends on the control scene.

### Limitations

This compares two implementations with their own shading, transparency, shadows and water materials. It does not isolate a GPU pass or predict full-game FPS. The game water budget uses the separate [GPU protocol](../../../docs/performance.md). The UE effect has no ST-FLIP data, submerged view or contact simulation. The cameras are static. A time pair shows movement and cannot establish temporal stability during camera motion.

## Plan and log

Use the contact zone, sheet silhouette and visible sampling artefacts as quality references. Retain the lake in both controls to avoid charging its normal rendering to the waterfall. Keep full-size image pairs, CSVs and run receipts under the local `.bench-out/water-cost/falls59/` directory.
