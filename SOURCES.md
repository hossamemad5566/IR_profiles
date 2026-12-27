# Where the IR codes come from

Updated 2026-12-27 (LIRC remotes added, IR-07; LIRC duplicates folded by key press, IR-72 B49; Flipper-IRDB added 2026-12-14). Every imported profile names its source in `source` and
is marked `"verified": false` until someone tests it on a real device.

The owner asked for every profile that can be found, whatever the licence.
So the database below includes data whose licence comes with conditions; they
are listed under "What each licence asks of you".

## Counts (9,928 profiles)

| Type | Profiles | From |
|---|---|---|
| ac | 616 | SmartIR 405 (`table`), Flipper-IRDB 182 (`table`), IRremoteESP8266 29 (`irac`) |
| tv | 917 | Flipper-IRDB 547, LIRC 169, irdb 164, SmartIR 37 |
| audio | 1,611 | irdb 782, Flipper-IRDB 559, LIRC 253, SmartIR 17 |
| video (DVD, Blu-ray, VCR) | 869 | irdb 322, LIRC 264, Flipper-IRDB 283 |
| settop (satellite, cable, media boxes) | 530 | Flipper-IRDB 249, irdb 160, LIRC 120, SmartIR 1 |
| projector | 218 | Flipper-IRDB 150, irdb 64, LIRC 4 |
| light | 197 | Flipper-IRDB 170, irdb 26, LIRC 1 |
| fan | 178 | Flipper-IRDB 163, SmartIR 15 |
| other | 4,792 | Flipper-IRDB 2,691, irdb 1,252, LIRC 849 (remotes whose device type the source doesn't name, plus heaters, purifiers, toys, cameras, switchers and the like) |

## Sources

| Source | What we took | Licence |
|---|---|---|
| [IRremoteESP8266](https://github.com/crankyoldgit/IRremoteESP8266) v2.9.0 | The firmware library. 29 `irac` A/C profiles that only name a protocol and model. | LGPL-2.1 |
| [SmartIR](https://github.com/smartHomeHub/SmartIR) | Every code file listed in its docs: 421 climate, 57 media player, 22 fan. | MIT (`LICENSES/SmartIR-MIT.txt`) |
| [irdb](https://github.com/probonopd/irdb) (probonopd) | All 3,206 CSV files in `codes/`; 2,770 gave at least one usable button. | Custom (`LICENSES/irdb-LICENSE.md`) |
| [Flipper-IRDB](https://github.com/Lucaslhm/Flipper-IRDB) (owner's fork `hossamemad5566/Flipper-IRDB`, commit 677dcea, 2026-12-08) | Every `.ir` file except `_Converted_/CSV` (see below): 5,826 files, 4,994 kept as new profiles. | CC0-1.0 (`LICENSES/Flipper-IRDB-CC0-1.0.txt`) |
| [LIRC remotes database](https://sourceforge.net/p/lirc-remotes/code/) (lirc-remotes, master 291b40f, read from the SourceForge web view on 2026-12-27) | Every `.lircd.conf` the remotes table lists: 2,764 files (4 listed files are missing in the repository). 1,660 kept as new profiles (1,975 before the B49 fold). | No licence file in the repository; LIRC itself is GPL-2.0. Marked `LicenseRef-LIRC-remotes`. |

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
- **LIRC remotes:** no licence is stated for the database. Every LIRC profile
  has `"source": {"name": "LIRC", "license": "LicenseRef-LIRC-remotes"}`, so
  the app can filter them out later if needed.

Attribution lines for the app's "About" screen:

- IR codes from SmartIR, Copyright (c) 2019 Vassilis Panos, MIT licence.
- Contains/accesses irdb by Simon Peter and contributors, used under permission (see above).
- IR codes from Flipper-IRDB, CC0 1.0.
- IR protocol support by IRremoteESP8266, LGPL-2.1.
- IR codes from the LIRC remotes database (lirc-remotes).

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

## How LIRC files were converted

`scripts/ir_profiles/lirc_import.py tree <lirc-remotes>/remotes --out profiles`
does it all (tests: `scripts/ir_profiles/test_lirc_import.py`).

- Each `begin remote` block becomes one profile (a file with several blocks
  gives several, named with the block's name). The brand is the repository
  folder; the `# brand:` comment only sets the spelling when it is the same
  name. The model is the file name. The type comes from the `# devices being
  controlled` comment, the model and the keys (same rules as irdb); A/C files
  have no state table, so they go under `other`.
- Each code is turned into microsecond timings the way lircd sends it
  (header, lead, pre data, code, post data, trail, foot, then the gap, with
  `CONST_LENGTH` and `REVERSE`): `SPACE_ENC` as pulse distance, `RC5` and
  `SHIFT_ENC` as bi-phase, `RC6` as bi-phase with the double-length trailer
  bit (`rc6_mask`, or from `toggle_bit`; RC6 codes are stored inverted in
  lircd.conf, which the same bi-phase rule handles), and `raw_codes` as they
  are. Timings that match NEC, Samsung or Sony became `protocol` signals
  (24,000 keys); the rest are Broadlink raw with the file's carrier frequency
  (`frequency`, default 38 kHz) and its `min_repeat` as the repeat count
  (54,000 keys). The toggle bit is always sent as 0.
- Key names go through the irdb mapping (`KEY_VOLUMEUP` to `vol_up`,
  `KEY_1` to `num_1`).
- Skipped: 224 remotes with no timings (codes for one receiver, like IRMan
  or USB-UIRT scan codes), 28 XMP / RC-MM, 3 with an unknown encoding, 14
  with no codes or missing timings, 2 files with no remote.
- Duplicates: a LIRC remote whose key presses are all already in a profile of
  the same brand (any type) is not added; that profile lists the file in
  `also_in` (1,434 remotes, listed in 1,088 profiles). Key presses are compared
  with `grc_ir.profile_sem_codes`: raw timings that decode to NEC, SAMSUNG,
  SONY, RC5 or Panasonic count as that protocol code (the RC5 toggle bit is
  ignored), and other pulse-distance timings are compared by their bits.
  A remote is folded only when the kept profile has at least as many key
  names and isn't listed under "other" while the LIRC one has a type
  (`lirc_import.can_fold`); otherwise both stay.
  Before IR-72 B49 only identical stored codes counted, so 315 remotes that
  irdb or Flipper-IRDB stored as protocol codes and LIRC as raw timings (or
  the other way round) were added twice; `lirc_import.py fold profiles` folded them. Ids are `<type>-<brand>-l<n>` (n = position of the file in the
  sorted list, a letter added for files with several remotes).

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
- **LIRC remotes:** XMP, RC-MM and receiver-specific files (about 260
  remotes) are left out, see "How LIRC files were converted".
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
