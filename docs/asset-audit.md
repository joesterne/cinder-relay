# Cinder Relay graphics and hardware audit

Historical Color Only audit. See [the monochrome compatibility pass](monochrome-compatibility.md) for the current mixed-mode project and ROM.

Audited November 26, 2026, in the freshly cloned `cinder-relay` checkout, based on commit `8f1a2de2422b884a904142b113801046c1a15372`.

**Result:** the project builds successfully as a Game Boy Color-only ROM. No background or sprite image exceeds the selected hardware/engine limits. Two incorrect sprite tile-count metadata values were corrected. The original project already compiled; these corrections repair asset accounting and sprite-swap reservations, rather than a previously failing compiler invocation.

## Corrections

| Resource | Stored 8×16 tile pairs before | Correct count, verified from compiled ROM |
| --- | ---: | ---: |
| `assets/sprites/trail_walker.png.gbsres` | 5 | 15 |
| `assets/sprites/trail_pair.png.gbsres` | 5 | 31 |

GB Studio 4.3.2 uses these stored counts to size scripted sprite-swap reservations. The 12 travel scenes previously emitted a reservation of 6 8×8 tiles per VRAM bank; they now reserve 32, enough for Traveler and Bramble's compiled 32/30 bank split. The arcade's Trail Walker reservation changes from 6 to 16, matching its 16/14 split. The scene loader also accounts for the initially loaded sprite, so the old values do not establish that an overlap was occurring in this actor-free project.

All 61 PNGs in the repository are byte-identical to HEAD. Every compiled background and sprite tile payload is identical before and after the correction. Animation frames, collision bounds, scene scripts, and palette assignments are unchanged.

## Coverage and limits

- Audited all 54 background PNGs, all 4 sprite PNGs and their animation metadata, and all 53 scenes, including script-referenced sprite swaps.
- Project settings: `colorMode: color`, `spriteMode: 8x16`, automatic background tile flips enabled.
- Backgrounds are 160×144 or 160×240 pixels, aligned to 8×8 tiles. All satisfy GB Studio's dimension and area constraints.
- Maximum background allocation is **324 of 384 unique 8×8 tiles**, on `wrist_kiln.png`, leaving 60 tiles. Without flipped-tile reuse, its count is 333, also within the Color Only budget.
- Background pixels use at most four source shades. Manual palettes consume at most three background palette slots per scene, with slot 7 reserved for UI. Sprites reference one object palette slot.
- The grayscale backgrounds use `#000000 / #555555 / #aaaaaa / #ffffff`. GB Studio 4.3.2 maps these to four distinct native color indices; the compiled counts agree with the analyzer. The plugin's static color projection does not recognize those shades, so its contact sheet is not reliable evidence of final scene colors. The actual browser export displayed the title in color.
- Sprite slices are within PNG bounds. Opaque sprite pixels use the permitted three native shades with the existing transparency convention.
- Largest authored sprite frame: Traveler and Bramble, four 8×16 hardware objects on one scanline. Other sheets use two. These are below the hardware's 40-object total and 10-object scanline limits. There are no placed actors in this project. These are static checks, not an exhaustive runtime flicker test.
- Compiled sprites: Cabinet hook = 2 pairs; Trail Walker = 15 pairs; Traveler and Bramble = 31 pairs. The combined referenced travel-scene total is 46 pairs, well below even the conservative 128-pair Color Only allowance. Actual swaps use the player reservation verified above.
- `workshop.png` and `workshop_player.png` are not used by the current 53 scenes; both were statically audited, but the compiler omits their unused data.

**Original Game Boy compatibility:** this project deliberately targets Game Boy Color only. 36 backgrounds exceed the 192-tile monochrome/mixed budget without Color Only flip reuse. Supporting original monochrome hardware would require a separate art/compatibility pass; changing the current color mode is not part of this repair.

## Build verification

- Official GB Studio CLI 4.3.2; managed GBDK 4.5.0 dependencies prepared on this computer.
- Final native build exited 0, with no asset diagnostics; valid CGB-only cartridge header and logo.
- ROM size: 524,288 bytes (512 KiB).
- Native ROM: [Cinder Relay.gbc](../build/asset-audit/Cinder%20Relay.gbc).
- SHA-256: `895349bb2623722fe2e914df18780fc5eafe629054659dbd70008dcd16a8ef77`.
- Native source-debug sidecars match the final project revision.
- Official web export also compiled and displayed the title screen in Codex's built-in browser. That export is a separate build; it does not establish physical hardware behavior or complete gameplay coverage.
- Non-blocking build messages: 1,288 legacy `EVENT_IF_VALUE` deprecation notices and the CLI's Node `DEP0190` warning. No script migration was made during this graphics audit.
- An intermediate debug-artifact attempt detected a stale source revision immediately after the external metadata edits. A strong project refresh and a clean subsequent build resolved it; only the final matching artifact is reported as verified.

Evidence is retained under [artifacts/asset-audit](../artifacts/asset-audit/): initial per-asset/per-scene analysis, original compiled tile counts, final build log and metadata, and compiled before/after reservation verification. These generated files and the audit ROM use existing Git-ignored output directories.

## Background tile inventory

Counts are exact aligned 8×8 source patterns and counts with horizontal/vertical flip deduplication. The latter matches the enabled Color Only build for all 53 used backgrounds. The unused workshop background is source-only.

| Background | Pixels | Unique tiles | With flips | Remaining of 384 |
| --- | --- | ---: | ---: | ---: |
| `arcade.png` | 160×144 | 123 | 118 | 266 |
| `ashcrow.png` | 160×144 | 166 | 162 | 222 |
| `bench.png` | 160×144 | 173 | 162 | 222 |
| `bogbell.png` | 160×144 | 159 | 144 | 240 |
| `bramble.png` | 160×144 | 207 | 204 | 180 |
| `cokemole.png` | 160×144 | 147 | 145 | 239 |
| `crane.png` | 160×144 | 95 | 91 | 293 |
| `den.png` | 160×144 | 193 | 186 | 198 |
| `echo.png` | 160×144 | 95 | 88 | 296 |
| `fen.png` | 160×144 | 204 | 189 | 195 |
| `furnace_ox.png` | 160×144 | 174 | 170 | 214 |
| `hearth.png` | 160×144 | 206 | 191 | 193 |
| `jack.png` | 160×144 | 193 | 175 | 209 |
| `kiln.png` | 160×144 | 205 | 192 | 192 |
| `map_bench.png` | 160×144 | 235 | 225 | 159 |
| `map_den.png` | 160×144 | 236 | 226 | 158 |
| `map_fen.png` | 160×144 | 227 | 217 | 167 |
| `map_hearth.png` | 160×144 | 230 | 220 | 164 |
| `map_kiln.png` | 160×144 | 227 | 221 | 163 |
| `map_spire.png` | 160×144 | 229 | 219 | 165 |
| `map_yard.png` | 160×144 | 227 | 221 | 163 |
| `mire_crown.png` | 160×144 | 181 | 163 | 221 |
| `moth.png` | 160×144 | 210 | 197 | 187 |
| `ram.png` | 160×144 | 189 | 178 | 206 |
| `reedhart.png` | 160×144 | 163 | 148 | 236 |
| `rivetbat.png` | 160×144 | 149 | 148 | 236 |
| `road_bench_hearth.png` | 160×144 | 225 | 217 | 167 |
| `road_den_hearth.png` | 160×144 | 218 | 211 | 173 |
| `road_fen_hearth.png` | 160×144 | 219 | 214 | 170 |
| `road_fen_spire.png` | 160×144 | 215 | 209 | 175 |
| `road_hearth_bench.png` | 160×144 | 196 | 188 | 196 |
| `road_hearth_den.png` | 160×144 | 212 | 202 | 182 |
| `road_hearth_yard.png` | 160×144 | 223 | 211 | 173 |
| `road_kiln_fen.png` | 160×144 | 220 | 214 | 170 |
| `road_kiln_yard.png` | 160×144 | 225 | 216 | 168 |
| `road_spire_fen.png` | 160×144 | 230 | 221 | 163 |
| `road_yard_hearth.png` | 160×144 | 232 | 225 | 159 |
| `road_yard_kiln.png` | 160×144 | 228 | 217 | 167 |
| `rustclaw.png` | 160×144 | 182 | 179 | 205 |
| `siltnewt.png` | 160×144 | 158 | 145 | 239 |
| `spire.png` | 160×144 | 204 | 190 | 194 |
| `spoolasp.png` | 160×144 | 149 | 144 | 240 |
| `stormray.png` | 160×144 | 173 | 152 | 232 |
| `title.png` | 160×144 | 196 | 190 | 194 |
| `voltfin.png` | 160×144 | 170 | 157 | 227 |
| `workshop.png` | 160×144 | 16 | 14 | 370 |
| `wrist_bench.png` | 160×240 | 290 | 277 | 107 |
| `wrist_den.png` | 160×240 | 322 | 309 | 75 |
| `wrist_fen.png` | 160×240 | 324 | 309 | 75 |
| `wrist_hearth.png` | 160×240 | 320 | 310 | 74 |
| `wrist_kiln.png` | 160×240 | 333 | 324 | 60 |
| `wrist_spire.png` | 160×240 | 321 | 309 | 75 |
| `wrist_yard.png` | 160×240 | 330 | 321 | 63 |
| `yard.png` | 160×144 | 201 | 197 | 187 |

## References

- [GB Studio background requirements](https://www.gbstudio.dev/docs/assets/backgrounds/)
- [GB Studio scene and tile limits](https://www.gbstudio.dev/docs/project-editor/scenes/limits/)
- [GB Studio sprite requirements](https://www.gbstudio.dev/docs/assets/sprites/)
- [Pan Docs OAM specification](https://github.com/gbdev/pandocs/blob/master/src/OAM.md)
- Local GB Studio 4.3.2 source: `src/store/features/sprite/spriteMiddleware.ts` (stored tile-count units), `src/lib/compiler/compileData.ts` (sprite reservations), and `src/shared/lib/tiles/tileData.ts` (manual source-shade mapping).
