# Ready-made tools for the head with facial expressions (review 2026-11-10)

Why: The MPFB head pull under the 3a concept gave a different face with its registration ([reconciliation](likeness-3a-1.jpg)). The user question is whether there is an automatic path other than the MetaHuman. Review of open product pages and articles; the instruments themselves didn't start.

## Pictures of the head with the shape of the face

| Tool | Input | Output | Where does he work | Cost |
|---|---|---|---|---|
| [KeenFace](https://digitalproduction.com/2026/10/22/keenface-photos-3d-heads/) (KeenTools, october 2026) | 1–15 images, including generated character references | grid in the topology of MetaHuman with neck and shoulders, 4K PBR, 51 form ARKit under this head (no `tongueOut`), GLB/OBJ/FBX | cloud: studio in the browser and REST API | around €15 per head, 3 head new account free |
| [FaceBuilder for Blender](https://keentools.io/products/facebuilder-for-blender) | a few photos, auto-alignment and hand dots | its own grid of three densities, 51 form ARKit, texture of species | locally Blender, macOS Apple Silicon | $19.99 month-to-month $191.88 yearly |
| [Character Creator + Headshot 3](https://www.cgchannel.com/?p=175693) (Reallusion) | photo-grid (Mesh Mode) |  CC 's character | Windows | $299 + $199 |

 KeenFace gives off a bald head, there are no eyes and teeth in the template. Headshot  Mesh Mode requires [remove hair and beard from the original grid](https://manual.reallusion.com/Headshot_for_CC/ENU/2.0/06-Mesh-Mode/Source-Mesh-Requirements.html). Forms ARKit at Headshot head composition FaceBuilder (Eyes, Teeth) Not Confirmed on Pages.

## Any net → face shape

- [OmniFaceRig](https://arxiv.org/abs/2606.08043) (Meta, june 2026): mouthless net → to 155 forms FACS, teeth, gums and tongue, 20–30 with on A100. Set open Omni-Bench; whether the code is posted and under what license is not confirmed.
- [MetaHuman Facial Rig Transfer](https://superhivemarket.com/products/mhfrt) — addon Blender 4.5–5.2, $24.99: pulls the cell in topology MetaHuman on any head 52 form ARKit, Unreal is not required.
- [FaceKeys](https://superhivemarket.com/products/facekeys)  [Faceit](https://superhivemarket.com/products/faceit) addons Blender, 52 form ARKit on the finished grid; FaceKeys finds the face points himself, Faceit - by hand placed.
- [Polywink](https://www.cgchannel.com/2018/07/polywink-creates-blendshapes-and-rigs-for-any-head-model/) — service: Load your head, get 52 form in a day ARKit.  2018–2019 years, price not found.

 3D (Tripo, Meshy, Rodin, Hunyuan3D) do not give the shape of the face, only the skeleton of the body.

## What does it mean for us

- No one makes hair or beard: they remain separate parts from the generator.
-  ARKit shapes fitted under the head close the open question of Mark: Audio2Face can give weight ARKit.
- Changing the grid with MPFB is a new assembly of eyes, teeth and tongue and a new unloading; volume unappreciated.
- Untested: how these tools read a drawn concept with a beard; can I put a grid in an open repository in topology MetaHuman.

## Free local options (same day check)

The user rejected paid services: the project is open and free, you can not pay for the head, you need to start with free and local.

- Ready free "picture → head with the shapes of the face" was not found. [OmniFaceRig](https://github.com/facebookresearch/omnifacerig) only a set of data is posted under a non-profit license.
- [ICT-FaceKit](https://github.com/ICT-VGL/ICT-FaceKit) —  MIT, 26 719 vertices, 53 shapes with the names ARKit, eyes, teeth, tongue and eyelashes; there are no textures, and you still need to pull the grid in the test environmentard yourself. A backup grid if MPFB rests in shapes.
- The working path is ours: Pixal3D (MIT, dev-ubuntu) gives a model with color, grid and shapes — MPFB. What she's doing is written down in [skin.md](skin.md#2-color-and-hair-from-the-generator-model).
