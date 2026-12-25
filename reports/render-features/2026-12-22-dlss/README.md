# NVIDIA DLSS on Vulkan

2026-12-22. Status: implemented, **off by default and not in ordinary builds**. It runs on an RTX 3080 under Windows, where it costs more than our TAAU ([results](#rtx-3080)).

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

Not checked: `VK_EXT_descriptor_heap` together with NGX.

## RTX 3080

Windows, MSVC build, real driver, 2560×1440, 2026-12-22.

- **It runs**, also with ray tracing, through world changes, saves and changes of the dynamic scale.
- **Speed.** On the market in motion at 2/3 of the frame the GPU takes 5.8 ms with TAAU and 7.1 ms with DLSS. The pass itself costs 1.65 ms. In the forest bench DLSS at 1/2 is 0.3–0.9 ms faster than TAAU at 2/3, and TAAU at 1/2 is 1.8–2.2 ms faster.
- **View.** Shadow edges and leaves are cleaner than with TAAU at 1/2, foliage is softer. Small bright details are damped: a torch flame is about 12 % darker than the reference. The cause was not found, `AutoExposure` is the first thing to check.

Open: a clip with a change of scale, and DLSS at 2/3 in motion.
