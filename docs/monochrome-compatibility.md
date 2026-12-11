# Monochrome compatibility pass

Completed November 27, 2026, against the local checkout based on `8f1a2de2422b884a904142b113801046c1a15372`. Prepared for publication to GitHub on November 28, 2026.

The project now uses GB Studio's mixed color mode. The official GB Studio 4.3.2 / GBDK 4.5.0 build succeeds with no asset diagnostics. Its 512 KiB ROM has CGB flag `0x80`, supporting original Game Boy and Game Boy Color. Header, Nintendo logo and global checksum checks pass.

ROM: [Cinder Relay.gb](../build/Cinder%20Relay.gb)

Current ROM SHA-256: `fb31740d4af92863c401f74cf76cd7cc5f1fe9c02369545cd030a9f3f3789a01`

## December 11 update

The current ROM includes autosave at eight safe location menus and the December 6 background reductions. Thirty-five backgrounds previously at 192 unique tiles now use 182 each; all 54 backgrounds are at or below 189. The reduction tool supports a custom tile limit and retaining existing wrist scenery during reduction.

The official autosave ROM build succeeded with no asset diagnostics. The 512 KiB ROM has color flag `0x80`, a valid Nintendo logo and header checksum, and 32 KiB battery-backed cartridge RAM. Automated checkpoint checks cover all eight save locations and their safe load destinations. In the browser export, a new expedition reached the Switchyard without manual saving; restarting the game and selecting Continue restored the Switchyard menu.

The exact current ROM was written to Chromatic Player 01 with vendor-reported success on December 11. Physical boot and save retention across a power cycle are still awaiting on-device confirmation. Headless emulator testing was blocked by an existing recording lease; it was not removed. This update does not establish a complete playthrough.

Run `python3 tools/test-autosave.py` for checkpoint checks. Autosave and the existing manual save share slot 0; see the README for save timing.

## Historical November build

November 28 ROM SHA-256: `a7c04b3decd2b6509df036429f18ac4b9b2cb17e69ef0a4de4f0ae802fb21e3b`

The published ROM was rebuilt November 28, 2026, from commit `af78337d59dacb17198b5e226f425011e7d7ff10`. The official compiler exited 0 with no asset diagnostics; cartridge header, logo and global checksum validation passed. Source checks passed for all 54 backgrounds and 56 menus. This rebuild has not been separately playtested. Local build evidence is retained in `artifacts/build-check-2026-11-28/`.

## Repairs

- Reduced 36 over-budget backgrounds to at most 192 distinct, unflipped 8×8 tiles. All 54 backgrounds now pass; 18 are unchanged. Thirty-five images are exactly at the limit, so future additions must reuse tiles or remove existing patterns.
- Simplified gray ground texture and minor scenery detail. Non-wrist images change at most 1.15% of pixels. Wrist images change 4.09–5.60%, primarily dirt texture, fade repetition and sky detail. The largest, wrist_kiln, falls from 333 to 192 tiles; wrist_bench falls from 290 to 187.
- Independently compared protected regions with originals: labels, map routes and nodes, Bramble and Glasswing portrait regions, wrist hands, terminal faces and wrist suns remain pixel-exact. Dimensions, collisions, scripts, identifiers and palette assignments remain unchanged.
- Retained the preceding audit's sprite metadata corrections: Trail Walker uses 15 pairs and Traveler and Bramble uses 31 pairs. All 12 compiled travel scenes now reserve 62 8×8 sprite tiles in the single monochrome VRAM bank. Compiled sprite sheets use 30, 62 and 4 tiles respectively for walker, pair and cabinet hook.
- Fixed a runtime text-buffer overflow found during DMG playtesting. The partner menu required 61 tiles; the Kiln Post and Salt Spire menus required 57 each, exceeding the engine's 52-tile DMG text buffer. Converted the existing font to variable-width spacing, preserving every visible glyph shape. The menus now require 48, 42 and 42 tiles. All 56 menu events fit both tile and column-width budgets. No menu choices or gameplay scripts were changed.

Variable-width font margins follow [GB Studio's font format](https://github.com/chrismaltby/gb-studio-docs/blob/main/docs/settings.md). The 52-tile limit and wrapping behavior were verified in the installed engine's `ui.h` and `ui.c`.

## Verification and limits

The detailed compiled-payload and runtime observations below apply to the original compatibility ROM, SHA-256 `f4188b915e807db69856dca9b57873f82208bca1618b42739c5f6980722aeeb0`. They are retained as historical evidence; the November 28 rebuild is identified above.

- Native analysis covered 54 backgrounds, four sprites and 53 scenes, with no failing asset/scene checks.
- Independently decoded the final ROM: all 53 compiled background tile payloads exactly match their source PNG patterns, each within 192 tiles. The unused workshop image was checked at source level.
- Final ROM ran in PyBoy 2.7.0 with `cgb:false`: title, new-game dialogue, Hearth Well menu, wrist raise, readable map and return to the location menu were observed. The revised font rendered correctly in the tested dialogue and Hearth menu.
- Before the font repair, DMG testing additionally reached the kennel and Bramble portrait. The traveler used two visible hardware objects with no scanline overflow at the inspected frame. These observations are from the pre-font build, not the final ROM.
- The partner-menu overflow was observed before repair; its corrected tile allocation is statically verified. Resumed runtime verification was blocked by an unresolved recording lease in the plugin. No lock was removed or recording overwritten.
- A separate official browser export displayed the revised backgrounds in color before the font repair. Final-ROM CGB gameplay, complete playthrough, save/load and physical hardware behavior have not been verified.
- Existing legacy EVENT_IF_VALUE and Node DEP0190 deprecation messages remain nonblocking.

## Reproduction and retained originals

Run `python3 tools/check-graphics.py` with Pillow installed to check all background and menu budgets. The completed run used Pillow 12.3.0. This source checker complements the official compiler and emulator; it does not replace them.

`tools/prepare-monochrome-backgrounds.py` stages deterministic background reductions in a new directory using Pillow and NumPy. Inspect its comparisons before copying output into assets. It never overwrites source assets directly.

The original project, backgrounds and font are retained under `artifacts/monochrome-compatibility/`. The accepted artwork and before/after comparisons are in `staged-backgrounds-v4/`; earlier staging directories are discarded design iterations. The same evidence directory contains `source-check.json`, `native-graphics-analysis.json`, `compiled-verification.json`, `menu-budget-before.json`, and final build metadata/logs. Generated evidence and intermediate ROMs are Git-ignored; the verified compatible ROM is tracked at `build/Cinder Relay.gb`. The older tracked GitHub Color Only ROM is unchanged.
