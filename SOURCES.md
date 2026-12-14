# Where the IR codes come from

Updated 2026-12-14 (Flipper-IRDB added at 13:00 UTC). Every imported profile names its source in `source` and
is marked `"verified": false` until someone tests it on a real device.

The owner asked for every profile that can be found, whatever the licence.
So the database below includes data whose licence comes with conditions; they
are listed under "What each licence asks of you".

## Counts (8,268 profiles)

| Type | Profiles | From |
|---|---|---|
| ac | 616 | SmartIR 405 (`table`), Flipper-IRDB 182 (`table`), IRremoteESP8266 29 (`irac`) |
| tv | 748 | Flipper-IRDB 547, irdb 164, SmartIR 37 |
| audio | 1,358 | irdb 782, Flipper-IRDB 559, SmartIR 17 |
| video (DVD, Blu-ray, VCR) | 605 | irdb 322, Flipper-IRDB 283 |
| settop (satellite, cable, media boxes) | 410 | Flipper-IRDB 249, irdb 160, SmartIR 1 |
| projector | 214 | Flipper-IRDB 150, irdb 64 |
| light | 196 | Flipper-IRDB 170, irdb 26 |
| fan | 178 | Flipper-IRDB 163, SmartIR 15 |
| other | 3,943 | Flipper-IRDB 2,691, irdb 1,252 (remotes whose device type the source doesn't name, plus heaters, purifiers, toys, cameras, switchers and the like) |

## Sources

| Source | What we took | Licence |
|---|---|---|
| [IRremoteESP8266](https://github.com/crankyoldgit/IRremoteESP8266) v2.9.0 | The firmware library. 29 `irac` A/C profiles that only name a protocol and model. | LGPL-2.1 |
| [SmartIR](https://github.com/smartHomeHub/SmartIR) | Every code file listed in its docs: 421 climate, 57 media player, 22 fan. | MIT (`LICENSES/SmartIR-MIT.txt`) |
| [irdb](https://github.com/probonopd/irdb) (probonopd) | All 3,206 CSV files in `codes/`; 2,770 gave at least one usable button. | Custom (`LICENSES/irdb-LICENSE.md`) |
| [Flipper-IRDB](https://github.com/Lucaslhm/Flipper-IRDB) (owner's fork `hossamemad5566/Flipper-IRDB`, commit 677dcea, 2026-12-08) | Every `.ir` file except `_Converted_/CSV` (see below): 5,826 files, 4,994 kept as new profiles. | CC0-1.0 (`LICENSES/Flipper-IRDB-CC0-1.0.txt`) |

## What each licence asks of you

- **irdb:** before using it in a product you must open an issue on the irdb
  GitHub project telling them about the product, include the notice below in
  the product, and give the irdb team up to 3 free units on request. If you
  don't, their permission is revoked. Notice text:
  "Contains/accesses irdb by Simon Peter and contributors, used under
  permission. For licensing details and for information on how to contribute
  to the database, see https://github.com/probonopd/irdb".
  Every irdb profile has `"source": {"name": "irdb", "license": "LicenseRef-irdb"}`,
  so the app can filter them out later if needed.
- **SmartIR (MIT):** keep its copyright and licence text.
- **IRremoteESP8266 (LGPL-2.1):** library licence; the firmware links it.
- **Flipper-IRDB (CC0):** nothing required.

Attribution lines for the app's "About" screen:

- IR codes from SmartIR, Copyright (c) 2019 Vassilis Panos, MIT licence.
- Contains/accesses irdb by Simon Peter and contributors, used under permission (see above).
- IR codes from Flipper-IRDB, CC0 1.0.
- IR protocol support by IRremoteESP8266, LGPL-2.1.

## How irdb rows were converted

irdb stores `protocol, device, subdevice, function` per button. Protocols
IRremoteESP8266 can send became `protocol` signals: NEC/NEC1/NEC2 (and the
16-bit-function variants) as `NEC`, NECx1/NECx2 as `SAMSUNG`, Sony12/15/20,
RC5/RC5X, RC6 mode 0, JVC, Panasonic (Kaseikyo). These protocols were
generated as raw microsecond timings from their published definitions: Sharp,
Denon, Aiwa, Pioneer, Mitsubishi, RCA, RCA-38, Panasonic_Old, Akai, Emerson,
Kathrein, Proton, Thomson, Konka.

Not converted (rows skipped, about 15,000 of 113,000): MCE, G.I.Cable,
RECS80, Dish Network, DirecTV, TiVo, NEC1-y1/y2/y3, Nokia/Nokia32, XMP,
Zenith, Velleman, Fujitsu, RC5-7F, RC6-6-20, JVC-48, Samsung20/36 and other
rare ones. 437 irdb files had only such rows, so they have no profile.

Button names were mapped to the standard names in FORMAT.md section 3
(`KEY_VOLUMEUP` and `VOL+` both become `vol_up`); anything else keeps its
own name in lower case.

## How Flipper-IRDB files were converted

`scripts/ir_profiles/grc_ir.py flipper-tree <clone> --out profiles` does it all.

- Device type comes from the top folder (`TVs` to `tv`, `ACs` to `ac`,
  `SoundBars`/`Speakers`/receivers to `audio`, `Blu-Ray`/`DVD_Players`/`VCR`
  to `video`, cable/streaming/DVB-T boxes to `settop`, `LED_Lighting` to
  `light`, `Fans` to `fan`, `Projectors` to `projector`; heaters, purifiers,
  toys, cameras and the rest to `other`). In `_Converted_/IR_Plus` and
  `_Converted_/Pronto` the type is guessed from the file name (`SAT`, `DVD`,
  `TV`...), so most of those land in `other`.
- Brand comes from the brand folder. A brand that already exists keeps its
  existing spelling (so `GREE` files go under `Gree`).
- Parsed signals: NEC, NECext, Samsung32, SIRC/15/20, RC5, RC5X, RC6 and
  Kaseikyo (as IRremoteESP8266 `PANASONIC` 48-bit) become `protocol` signals.
  NEC42, Pioneer and RCA are generated as microsecond raw signals, the same
  way as for irdb (Aiwa, Pioneer and RCA definitions).
- Raw signals: decoded to NEC, SAMSUNG or SONY when the timings match, else
  stored as Broadlink raw with the file's carrier frequency.
- A/C files: keys named like `Cool_23`, `Heat_30`, `Dry`/`Dh`, `Auto` become
  `table` entries (`cool|-|-|23`), `Off`/`On` become `ac.off`/`ac.on`, and
  everything else (`TEMP+`, `Mode`, `Swing`...) goes in `buttons`. 34 A/C files
  have such state keys; the other 148 have plain keys only, so their table is
  empty and the app should show their `buttons`.
- Keys with the same name but different codes (universal files list many
  power codes) are kept as `power`, `power_2`, `power_3`...
- Duplicates: a Flipper file whose codes are all already in a profile of the
  same brand (from any source, or an earlier Flipper file) is not added. That
  profile gets the file in its `also_in` list instead (CC0 attribution).
  831 files were folded in this way. Raw codes only count as equal when
  they match exactly, so a few near-duplicates remain.
- Profile ids: `<type>-<brand>-f<n>`, where `n` is the file's position in the
  import order (main folders, then `_Converted_/Other`, `IR_Plus`, `Pronto`).
  Re-running on a newer clone may renumber them.
- Skipped: 19 single signals with broken data, 1 file with no usable signal.
- `_Converted_/CSV` (3,175 files) is left out on purpose: it is irdb
  re-written with every row stored as NECext, so its RC5, Sony, JVC and other
  rows carry the wrong protocol. irdb is already imported directly, from the
  original files.

## Left out

- 13 SmartIR climate sets for the Xiaomi controller: their codes use Xiaomi's
  compressed format, which can't be decoded here.
- 7 SmartIR fan sets: they are 433 MHz radio codes, not infrared.
- 3 SmartIR files linked from its docs that don't exist in the repo (404),
  and individual broken codes inside some files (the script prints which).
- SmartIR "Channel 11"-style macros (several keys in a row).
- irdb A/C entries are only plain buttons with no state table, so they are
  filed under `other`.

## Limits

- Nothing here is tested on a real device yet.
- **LIRC remotes database:** its host isn't reachable from this session.
  Part of it is in anyway: irdb imported many LIRC files (the
  `Unknown <remote>` models).
- irdb device types come from folder names, so some profiles are filed
  under `other` or the wrong type.
- A/C `table` profiles are big (typical 86 KB, largest 3 MB). See FORMAT.md
  section 6f for what fits on the ESP.

## Egyptian brands: what to expect

| Brand | A/C | Note |
|---|---|---|
| Samsung, LG, Sharp, Toshiba, TCL, Gree, Midea, Haier | `irac` + many `table` sets | Try the `irac` profile first; it covers every state in a tiny file. |
| Carrier (Miraco) | `table` sets + `irac` guesses | Which protocol Egyptian Carrier units use isn't documented; learn mode will tell. |
| Tornado (El Araby) | 8 `table` sets | No protocol in IRremoteESP8266. |
| Unionaire | 1 `table` set (Artify) | No protocol in IRremoteESP8266. |
| Fresh | none | No open data found. Use learn mode. |
