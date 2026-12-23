# NVIDIA DLSS on Vulkan

2026-12-22. Status: implemented, **off by default and not in ordinary builds**. Not run on a real NVIDIA card yet: neither the picture nor the speed is known.

## Goal

DLSS Super Resolution as an alternative to our TAAU on RTX cards, at the same internal resolution. The user chose it on 2026-12-22, knowing that it brings a closed library.

## What was already there

The MetalFX Temporal study left the whole path in the renderer: `Encoder::upscaleTemporal`, motion of the camera and objects, jitter with `8·(out/in)²` phases, mip bias `log2(in/out) − 1`, bloom and tonemapping at the screen's size. Vulkan only lacked the backend.

| Input | Ours | What DLSS wants |
|---|---|---|
| Jitter | the shift of the picture in input pixels, y down | the same: NVIDIA's Donut passes the offset it puts into the projection |
| Motion | from this point to where it was a frame ago, without jitter, in texture coordinates | the same direction, scaled to input pixels by `InMVScale` |
| Depth | 0 near, 1 far | the default, no `DepthInverted` |
| Colour | linear HDR before bloom | `IsHDR`, `AutoExposure` |
| Reactive mask | written for TAAU | not given: the guide (3.15) says not to use it with the current models |

## What is built

- [`vdlss.cpp`](../../../OpenGothic/lib/Tempest/Engine/gapi/vulkan/vdlss.cpp) is the only file that includes the SDK. It asks NGX for the Vulkan extensions, creates the feature, moves the depth into the layout NGX samples and back, and evaluates.
- After the evaluation the recording goes on in a new command buffer, because NGX leaves its own pipeline and descriptors bound.
- One instance is made for the largest input that the dynamic scale may ask for. Smaller inputs then reuse its memory and history. A new instance is made only when the output size changes.
- Preset K is pinned. L and M, the defaults for the lower modes, are tuned for RTX 40 and newer, and the target card is an RTX 3080.
- Fallbacks. No build option, no card, an old driver or a missing extension: our TAAU, and the reason in the log. A failed evaluation in the game: a plain enlarged frame, one line in the log.

## The proprietary SDK

NVIDIA's licence does not allow publishing the SDK outside an application, so nothing of it is in this repository. [`Dlss.cmake`](../../../OpenGothic/lib/Tempest/Engine/cmake/Dlss.cmake) downloads five headers, one static library and the 59 MB runtime from NVIDIA's repository, pinned by commit (310.9.16) and SHA-256. The option is off by default, and the packaging scripts do not ship the library.

Before a build with DLSS is given to other people, someone has to read the licence itself. As we read it, it asks for attribution and NVIDIA's marks (which need NVIDIA's approval), the notices of third-party code inside the library, user terms that protect the SDK, and a notification before a commercial release. This is not legal advice.

## Verification

Linux, software Vulkan (llvmpipe, 480×270, `OPENGOTHIC_MS=0`) with the validation layer.

- **The real SDK without an NVIDIA card:** builds, links, reports no DLSS, and TAAU draws.
- **A stand-in for NGX with the same entry points.** It checks sizes and flags, uses the images in the layouts the guide requires and enlarges the frame by a blit.
  - Six frames: sizes, motion scale, depth aspect and jitter as expected, history reset only on the first frame, everything released at exit.
  - Dynamic scale: 320×180 to 240×135 with one instance and no reset.
  - A failure at frame 3, a missing extension, a refused initialization and `OPENGOTHIC_DLSS=0`: the game goes on.
  - No synchronization or usage errors. The undefined-layout messages on the first frame also appear without DLSS.
- **Without the option:** 8 frames with TAAU at 2/3 are bit-identical to the renderer before this change.

Not checked: the picture, the cost, an MSVC build, a real NVIDIA driver, mesh shaders, async compute, ray tracing, `VK_EXT_descriptor_heap` together with NGX.

## Next: RTX 3080

1. **It runs.** The log has `dlss: available` and `dlss: quality`, no `dlss: evaluate`.
2. **Speed.** `perf-market-walk`, TAAU against DLSS at 2/3 in A/B/B/A order, GPU and frame P50/P95/P99 and the pass itself.
3. **View.** Trails behind figures, particles and fire without the mask, foliage, thin ropes. A picture that shakes or smears as a whole means a wrong sign: `OPENGOTHIC_UPSCALE_JITTER_SIGN`.
4. **Dynamic scale.** No stall and no restart of the picture on a change.
