---
name: asset-manifest
description: Track delivery, replacement, removal and acceptance of GothicAI game assets. Compare the working installation against the manifest and inventory of original models.
---

# Tracking game assets

The [manifest](../../../data/content/manifest.json) describes the project's working installation on Mac. The [delivery guide](../../../docs/content-delivery.md#composition-of-the-work-game) covers distribution to players and the scope of the model inventory.

## What changed

- If the candidate stayed in Blender, `content-staging` or a separate test environment, record its version and path in the asset log. That completes tracking for this candidate. Installing it in the working game requires instructions.
- If files in the working game changed or the user made a decision on the installed version, update the manifest in the same change. Preserve snapshot information when only the decision changed.

## Working installation

1. **Check the working files.** Run the following command from the repository root before and after editing. It reads the installation directory and reports added, modified and missing paths, actual `[SHA-256, bytes]` pairs and differences in totals. Exit code 0 means a match. On another machine, supply the path to a verified copy of the same snapshot. If the required snapshot is unavailable, report which version still needs checking.

   ```sh
   python3 .agents/skills/asset-manifest/scripts/compare_install.py ~/.local/share/gothic-ai/content
   ```

2. **Update the component and decision.** Under `components`, record the affected `files` and any in-game names in `entries`. Shared indexes belong to `installation-indexes`. Each path has exactly one owner. In `evidence`, link to the repository record supporting the version and decision. Use `installed_under_review` for an installed trial. Follow the `decisions` dictionary for other values. An explicit user choice applies to the specified version or listed variants. For partial acceptance, maintain named lists within the component. On replacement or removal, check which files actually disappeared from disk.
3. **Check what changed in the original inventory.** Compare the game key against the base indexes and the installed binding. If an original model changes status, move its name between the lists in `original_models.geometry` and recalculate `original_models.basis.counts`. Update the relevant `original_models` entries for individual NPCs, body variants, placements and world chunks. Check `model_companions` for skeletons and animations. After removing an override, check the remaining bindings to that model. A texture change leaves geometry status unchanged. Track new objects with no base equivalent in their own component.
4. **Verify the entire snapshot.** When files change, update the root `date` and record path count, bytes and unique SHA count in `installed_snapshot`. When the build set changes, record its `staging_set` and the SHA-256 of its `composition.json` in `staging_manifest_sha256`. Verify `working_set_audit` against the set and the installed indexes. For `matches_feed`, compare the entire table of paths and pairs with `play-content/current.json` in storage. Set `matches_feed: true` only for an exact match. The SHA-256 and publication time must refer to the same copy of `current.json`. If concurrent work caused unrelated differences, retain their attribution and verify against a reproducible version before recording the results.

Report the component, version and verification result. Present only the options that still require a user decision.
