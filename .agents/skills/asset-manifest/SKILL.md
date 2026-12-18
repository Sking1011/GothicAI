---
name: asset-manifest
description: Track GothicAI asset delivery, replacement, removal and acceptance. Audit the Mac installation against the manifest and original model inventory.
---

# Game asset manifest

## When to update

- For candidates kept in Blender, `content-staging` or a test environment, log the version and path in the asset report. Installation requires separate user approval.
- Update the [manifest](../../../data/content/manifest.json) whenever the Mac installation changes or the user decides on an installed version. Do this in the same change. If only the decision changes, preserve the snapshot.

## Ownership and acceptance

Give each installed path one owner under `components`. Put shared indexes in `installation-indexes`. Record game keys in `entries` and cite repository records for the version and decision in `evidence`. Use a value from `decisions`, including `installed_under_review` for trials. Apply acceptance only to the named version or variants. List partial decisions explicitly.

For [model coverage](../../../docs/content-delivery.md#composition-of-the-work-game), compare base indexes with installed bindings. On removal or replacement, check which files disappeared and which bindings remain. Move affected names between `original_models.geometry` lists and refresh `original_models.basis.counts`. Check NPC heads, body variants, placements, world chunks and `model_companions` as applicable. Texture-only changes leave geometry status intact. Track new objects without a base equivalent in their own component.

## Verification

Run this read-only check from the repo root before and after the change. On another host, pass the path to a verified copy of the Mac snapshot.

```sh
python3 .agents/skills/asset-manifest/scripts/compare_install.py ~/.local/share/gothic-ai/content
```

Exit 0 confirms unique path ownership, matching paths and `[SHA-256, bytes]` pairs, and totals for files, bytes and unique hashes. Verify decisions, evidence and inventory separately. If unrelated files changed, preserve their attribution and verify a reproducible snapshot.

When files change, refresh `date`, `components` file records and `installed_snapshot` totals. The script does not check staging or the feed.

- **Staging** — Verify and refresh `staging_set` and the SHA-256 of its `composition.json` in `staging_manifest_sha256`. Compare staged and installed payload hashes and indexes to update `installed_snapshot.working_set_audit`. Count an index entry as unchanged only when its key and full JSON value match.
- **Feed** — Read one copy of `play-content/current.json` from storage. Hash its raw bytes for `feed_manifest_sha256` and confirm `feed_published_at` for that same publication. Set `matches_feed` to true only if both path sets and every file pair match.

Report the component, version, results and any checks blocked by missing snapshots or publication data.
