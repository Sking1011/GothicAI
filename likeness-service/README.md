# gothic-likeness

Light HTTP microservice on `dev-ubuntu` ( `47836` port) for automatic assessment of the similarity of NPC heads in the pipeline ICT-FaceKit (issue #2071).

## Models

1. **InsightFace `buffalo_l`** (`det_10g.onnx` + `w600k_r50.onnx` ArcFace + `2d106det.onnx`, ONNX Runtime CUDA): cosine proximity of identity (`512d`), 106 point landmarks of the face, IPD alignment in the face `512×512`.
2. **SegFormer Face Parsing** (`jonathandinu/face-parsing`, CelebAMask-HQ 19  `fp16`): Component IoU (`hair`, `eyes`, `brows`, `lips`, `nose`, `skin`), leakage of skin through the anterior edge of hair (`forehead_skin_leak`), parasitic cheek hair (`cheek_hair_leak`) and median `CIELAB ΔE` by zone.
3. **DINOv2-small** (`facebook/dinov2-small`, `fp16`,  `32×32` patch grid on `448×448`): global CLS cosine and local similarity by zone (`forehead_hairline`, `eyes`, `nose_bridge`, `nasolabial`, `lips_mustache`, `jaw_chin`).

## Contract HTTP

- `GET /health` → `200 {"status": "ok", "device": ..., "ort_provider": ..., "models": ...}` ( `503` during loading and warming up).
- `POST /compare` → JSON `{"concept_b64": "...", "render_b64": "...", "return_overlays": false}` → `identity_cosine`, `landmarks_geom`, `parsing`, `dinov2`, `aligned_lm106`, optionally `overlays`.
- `POST /compare-dino` → JSON `{"concept_b64": "...", "render_b64": "..."}` → universal comparison without a face detector (for flora and props, uses already loaded `dinov2-small`, `0 МБ` extra VRAM): `dinov2` (`global_cls_cosine`, `patch_fg_cosine`, `band_cosines`), `silhouette` (`iou`, `aspect_ratio_dev`, `fill_ratio_diff`), `color_lab`.
- `POST /analyze` → JSON `{"image_b64": "..."}` → `det_score`, `bbox`, `kps5`, `aligned_lm106`, `seg_classes_present`.

## Installation on a GPU server

In `.env`, set `GOTHIC_LIKENESS_URL=http://<tailscale-ip>:47836`, then execute:

```bash
scripts/deploy-gpu.sh likeness
```

Shutdown on `dev-ubuntu`: `systemctl --user disable --now gothic-likeness`.

## Checking without GPU

```bash
cd likeness-service && uv run --locked pytest -q
```
