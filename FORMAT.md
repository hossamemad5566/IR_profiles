# IR profile format (`grc-ir-profile`, version 1)

One JSON file describes one remote: a TV, a speaker/soundbar, an A/C, a fan, etc.
The firmware (ESP32 or ESP8266, Arduino + IRremoteESP8266 v2.9.x + ArduinoJson 7)
reads these files from LittleFS. The same files will later live in Firebase
unchanged.

Rules that keep it small enough for an ESP8266:

- Every file is self-contained. Load one profile at a time.
- A/C lookup tables are **flat** (one key per state), so the firmware can use
  an ArduinoJson `DeserializationOption::Filter` to pull out a single code
  without loading the whole file into RAM.
- Imported raw timings are stored as Broadlink base64 (about 1 byte per pulse),
  not as arrays of numbers.
- irdb codes in protocols that IRremoteESP8266 has no sender for (Sharp,
  Denon, Aiwa, Pioneer, Mitsubishi, RCA and a few more) are generated from
  the protocol definition as plain microsecond raw signals (shape 2c).

---

## 1. Top level

```json
{
  "format": "grc-ir-profile",
  "version": 1,
  "id": "tv-samsung-s1060",
  "name": "Samsung UE40F6500",
  "type": "tv",
  "brand": "Samsung",
  "model": "UE40F6500",
  "models": ["UE40F6500", "UE40H7000SL"],
  "remote": "",
  "source": {
    "name": "SmartIR",
    "ref": "codes/media_player/1060.json",
    "license": "MIT",
    "url": "https://github.com/smartHomeHub/SmartIR"
  },
  "verified": false,
  "notes": "",
  "buttons": { "power_off": { "type": "protocol", "protocol": "SAMSUNG", "value": "0xE0E019E6", "bits": 32 } },
  "ac": { }
}
```

| Field | Required | Meaning |
|---|---|---|
| `format` | yes | Always `"grc-ir-profile"`. |
| `version` | yes | Format version, `1`. Firmware should refuse a higher version. |
| `id` | yes | `[a-z0-9_-]`, at most 24 characters (firmware `PROFILE_ID_MAX`). The file is `<id>.json`. Imported ids: `<type>-<brand>-s<SmartIR code>`, `<type>-<brand>-i<irdb file number>`, `<type>-<brand>-f<Flipper file>`, `ac-<brand>-<protocol>-<model>`. |
| `name` | yes | Display name. |
| `type` | yes | `tv`, `audio` (speakers, soundbars, receivers, amplifiers), `ac`, `fan`, `projector`, `settop` (satellite, cable, IPTV, media boxes), `video` (DVD, Blu-ray, VCR), `light`, `other`. |
| `brand` | yes | Display brand. |
| `model` | no | One model name for lists (first of `models`), `""` if unknown. |
| `models` | no | All models the source says it works with. |
| `remote` | no | Remote model printed on the remote, if known. |
| `source` | yes | Where the codes came from. `name` is `SmartIR`, `irdb`, `Flipper-IRDB`, `IRremoteESP8266`, or `learned`. `license` is the SPDX id of the source data (`LicenseRef-irdb` for irdb, see SOURCES.md). |
| `verified` | yes | `true` only after someone tested it on the real device. Imported profiles start `false`. |
| `notes` | no | Free text. |
| `also_in` | no | Other source files with the same codes that were folded into this profile instead of being added again: list of `{name, ref, license}`. |
| `buttons` | yes (may be `{}` for A/C) | Map of button name to a **signal** (section 2). A/C profiles may use it for extra keys (light, ion, sleep...). |
| `ac` | for `type: "ac"` | A/C description (section 4). |
| `fan` | no | Fans from SmartIR: `{ "speeds": [...] }`, the speed names used in button names like `forward_low`. |
| `layout` | no | Added by the app (IR-67): how it draws this remote, kept apart from the codes. `{"v":1, "p": style, "s": [[group, key...]...], "h": [hidden keys], "l": {key: label}, "i": {key: icon}, "c": {key: colour}, "b": 1}` (big keys). Up to 3 KB, written with `update`. Store and imported profiles don't have it. See `mobile-app/lib/core/key_layout.dart`. |

## 2. Signal object

Every signal has a `type`: `protocol` (default when missing), `state` or `raw`.
This is the same shape the firmware's learn mode already writes
(`IrEngine::codeFromResult`), plus one new raw encoding (`enc: "broadlink"`).

### 2a. `protocol` (most TVs and audio, and learned simple codes)

```json
{ "type": "protocol", "protocol": "NEC", "value": "0x20DF10EF", "bits": 32, "repeat": 0 }
```

- `protocol`: IRremoteESP8266 protocol name, as `typeToString()` prints it
  (`NEC`, `SAMSUNG`, `SAMSUNG36`, `SONY`, `RC5`, `RC5X`, `RC6`, `SHARP`,
  `PANASONIC`, `LG`, `LG2`, `JVC`, `DENON`, ...). Firmware: `strToDecodeType()`.
- `value`: hex string, up to 64 bits, same as `results.value` when learning.
- `bits`: `results.bits`.
- `repeat` (optional, default 0): extra repeats. Imported `SONY` codes carry
  `repeat: 2` (Sony TVs ignore a single frame). Without `repeat`, the
  firmware sends `SAMSUNG` codes twice (1 extra repeat).
- Send: `irsend.send(type, value, bits, repeat)`.

### 2b. `state` (A/C style frames captured by learning)

```json
{ "type": "state", "protocol": "SAMSUNG_AC", "state": "02920FF00000F001D2FE7110D0F001", "bits": 112 }
```

- `state`: hex bytes (`results.state` when `hasACState(type)`).
- Send: `irsend.send(type, stateBytes, bits / 8)`.

### 2c. `raw` (anything without a known protocol)

Learned on the ESP (plain microseconds, mark first):
```json
{ "type": "raw", "freq": 38, "data": [9000, 4500, 560, 560, 560, 1690] }
```
Imported (Broadlink base64, about 1 byte per pulse):
```json
{ "type": "raw", "enc": "broadlink", "freq": 38, "data": "JgBQAAABKJIUEhQ3FBIUEhQSFBIUEhQ3..." }
```

- `enc`: `"us"` (default) = `data` is an array of microseconds.
  `"broadlink"` = `data` is a base64 Broadlink IR packet. **All imported raw
  codes use `broadlink`**, the firmware needs a decoder for it.
- `freq`: carrier in kHz (values >= 1000 are read as Hz). Default 38.
- Broadlink decoding (about 20 lines of C):
  1. base64 decode to bytes `b`.
  2. `b[0]` must be `0x26` (IR). `b[1]` = repeat count (send the sequence
     `1 + b[1]` times). `len = b[2] | b[3] << 8` = number of data bytes.
  3. Walk `b[4 .. 4+len)`: a byte `n != 0` is one duration of `n` ticks;
     a `0x00` byte means the next two bytes, big-endian, are the tick count.
  4. Duration in microseconds = `ticks * 8192 / 269` (1 tick = 30.45 us;
     a 9000 us NEC header is 296 ticks). Round to the nearest microsecond.
  5. Durations alternate mark, space, mark, space... starting with a mark.
     If the data ends on a space, that space (often > 20 ms) is the gap
     after the frame: drop it from the buffer you pass to `sendRaw()` (the
     buffer must end on a mark) and wait it out between repeats. Bytes after
     `4 + len` (the `0x0d 0x05` trailer and zero padding) are ignored.
  6. A/C frames can be long (up to ~600 durations); `RAW_MAX_LEN` 1024 covers
     everything in the starter set.
  `scripts/ir_profiles/grc_ir.py broadlink-decode <b64>` prints the timings to
  check a C decoder against.

## 3. Button names

Use these names so the app can draw a standard remote. Anything else is allowed
and is shown as an extra key.

| Group | Names |
|---|---|
| Power | `power` (toggle), `power_on`, `power_off` |
| Volume | `vol_up`, `vol_down`, `mute` |
| Channel | `ch_up`, `ch_down`, `ch_prev` |
| Numbers | `num_0` ... `num_9` |
| Navigation | `up`, `down`, `left`, `right`, `ok`, `back`, `exit`, `home`, `menu`, `info`, `guide` |
| Input | `input` (cycle), `input_<name>` (direct, e.g. `input_hdmi1`, `input_tv`) |
| Media | `play`, `pause`, `play_pause`, `stop`, `next`, `prev`, `ffwd`, `rewind`, `rec` |
| Audio | `bass_up`, `bass_down`, `treble_up`, `treble_down`, `sound_mode` |
| Colour keys | `red`, `green`, `yellow`, `blue` |
| Smart TV | `smart_hub`, `netflix`, `youtube`, `settings` |
| Fan | `speed_up`, `speed_down`, `oscillate`, `timer` |
| Receiver | `fav`, `tv_radio`, `subtitle`, `audio` (sound language or track; not `sound_mode`) |

If a remote has only `power_on`/`power_off` (or only `power`), the app shows one
power key and sends whatever exists.

## 4. A/C (`"type": "ac"`)

There are two engines. The firmware checks `ac.engine`; a missing `engine`
means `irac` (this is what learn mode already writes: `{protocol, model}`).

### 4a. `"engine": "irac"` (IRremoteESP8266 builds the code from a state)

Best option when the brand is supported by IRremoteESP8266: every
mode/fan/temp/swing combination works and the file is tiny.

```json
"ac": {
  "engine": "irac",
  "protocol": "SAMSUNG_AC",
  "model": -1,
  "modes": ["auto", "cool", "heat", "dry", "fan"],
  "fan": ["auto", "min", "low", "medium", "high", "max"],
  "swing_v": ["off", "auto"],
  "temp": { "min": 16, "max": 30, "step": 1, "unit": "C" },
  "features": ["turbo", "quiet", "econo", "light", "clean", "beep", "sleep"]
}
```

- `protocol`: `decode_type_t` name; must pass `IRac::isProtocolSupported()`.
- `model`: int, or string accepted by `IRac::strToModel()` (for example
  `"A907"`, `"AKB75215403"`, `"YAW1F"`, `"TAC09CHSD"`). `-1` = library default.
- `modes`, `fan`, `swing_v`, `swing_h`: names that `IRac::strToOpmode()`,
  `strToFanspeed()`, `strToSwingV()`, `strToSwingH()` accept. The app only
  offers these values.
- `features`: which `stdAc::state_t` booleans the UI should show.
- Send: fill `stdAc::state_t` (`protocol`, `model`, `power`, `mode`,
  `degrees`, `fanspeed`, `swingv`, ...) and call `IRac::sendAc(state, &prev)`.
  Keep `prev` so toggle-style protocols (Coolix, Midea swing) work.

### 4b. `"engine": "table"` (one recorded code per state)

Used for brands the library does not know (for example Tornado, Unionaire).
Each state the original remote can send is stored as one code.

```json
"ac": {
  "engine": "table",
  "modes": ["cool", "heat"],
  "fan": ["auto", "level1", "level2", "level3", "turbo"],
  "swing": [],
  "temp": { "min": 20, "max": 28, "step": 1, "unit": "C" },
  "enc": "broadlink",
  "freq": 38,
  "off": "JgAUAZtV...",
  "on": null,
  "table": {
    "cool|auto|-|24": "JgAUAZtV...",
    "cool|level1|-|24": "JgAUAZtV...",
    "fan|low|-|-": "JgAUAZtV..."
  }
}
```

- `table` keys are always `mode|fan|swing|temp`. A dimension that the remote
  does not use is `-`.
- `mode` values are normalised to `auto`, `cool`, `heat`, `dry`, `fan` where
  the source meaning is clear (`heat_cool` becomes `auto`, `fan_only` becomes
  `fan`). Other source names (`ai`, `ion`...) stay as they are.
- `fan` and `swing` values keep the source names (`level1`, `silent`,
  `vSwing`...); the app shows them as-is.
- `temp.unit` is `C` or `F` (some US remotes only send Fahrenheit; the
  `temp` part of the table keys is then in Fahrenheit too).
- `temp` keys are integers as text (`"24"`), or one decimal when the remote
  uses halves (`"24.5"`).
- Values are strings in the encoding given by `enc` (always `broadlink` in
  imported files), carrier `freq`.
- `off`: code to switch off. `on`: separate "on" code if the remote has one,
  otherwise `null` (sending any mode state turns it on).
- Lookup order in firmware (first hit wins):
  1. `mode|fan|swing|temp`
  2. `mode|fan|swing|-`
  3. `mode|fan|-|temp`
  4. `mode|fan|-|-`
  5. `mode|-|-|temp`
  6. `mode|-|-|-`
  If nothing matches, the state is not available on this remote; tell the app.
- ESP8266 tip: read one key with a filter:
  ```cpp
  JsonDocument filter;
  filter["ac"]["table"][key] = true;
  filter["ac"]["off"] = true;
  deserializeJson(doc, file, DeserializationOption::Filter(filter));
  ```
- Flipper-IRDB A/Cs with plain keys only (`TEMP+`, `Mode`...) have
  `engine: "table"` with an empty `table` and `modes: []`; all their keys are
  in `buttons`. The app should show those keys like a normal remote.
- Extra one-shot keys from the source remote (`light`, `ion`, `sleep`,
  `swing` toggle...) go in the profile's `buttons`, as raw signals.
- Table files are 10 to 260 KB. On ESP8266 always read them with a filter;
  never `deserializeJson()` the whole file.

## 5. Learned profiles

When the user teaches a new remote in learn mode:

- Decoded simple protocol: save shape 2a.
- Decoded A/C protocol with `IRac::isProtocolSupported()`: create an
  `engine: "irac"` profile from `results.decode_type` (and model when
  `IRAcUtils::decodeToState()` gives one) instead of storing single states.
- Anything else: save shape 2c with plain microseconds (no `enc`).
- `source.name = "learned"`, `source.license = "user"`, `verified = true`.

## 6. Index files (download over WiFi)

The ESP downloads only the profiles the user picks, like plugins, straight
from the repo's raw files. Every path below is relative to the `profiles/`
folder root, so `<base>/<path>` is the download address. Index files are
compact JSON (one line). `scripts/ir_profiles/grc_ir.py index` rebuilds all of
them; never edit them by hand.

Profile files are compact JSON too (no spaces), one profile per file.

### 6a. `index.json` (small, start here)

```json
{
 "format": "grc-ir-index", "version": 2, "count": 3276,
 "types": {
  "tv": { "count": 203, "brands": 77, "index": "index/tv.json" },
  "ac": { "count": 434, "brands": 119, "index": "index/ac.json" }
 },
 "all": "index/all.json"
}
```

### 6b. `index/<type>.json` (one per type)

Brands of that type and every profile entry of that type:

```json
{
 "format": "grc-ir-index-type", "version": 2, "type": "tv", "count": 203,
 "brands": [ { "brand": "Samsung", "slug": "samsung", "count": 12,
               "index": "index/tv/samsung.json", "bytes": 41000 } ],
 "profiles": [ <entry>, ... ]
}
```

### 6c. `index/<type>/<brand>.json` (one per brand of a type)

Same entries for one brand only. These are the smallest files (a few KB), so
an ESP8266 can parse one in RAM; the per-type files reach a few hundred KB
(`other`, `audio`), so on the ESP read those with an ArduinoJson filter or
use the per-brand files.

### 6d. `index/all.json`

Every entry in one list (about 2.7 MB). The phone app downloads it, keeps a copy for a day and searches it itself (IR-66). The ESP reads it with a filter only for `store_search` without a type, which the app uses when the phone has no internet.

### 6d2. `index/byid/<prefix>/<xx>.json` (look up one id)

Small files the firmware reads to install or update a profile by id
(IR-72 B40). `<prefix>` is the id up to its first `-`; `<xx>` is the first
two letters of what follows it, without the id's last `-` part
(`other-sony-f1234` is in `index/byid/other/so.json`). Each entry has only
`id`, `path`, `size`, `sha256`, `brand` and, for A/Cs, `engine` and
`protocol`. The biggest is about 55 KB; `index/other.json` is 1.3 MB. The
firmware falls back to `index/<prefix>.json` when a file or an id is
missing, so an older index still works.

### 6e. Entry

```json
{ "id": "tv-samsung-s1060", "name": "Samsung UE40F6500", "type": "tv",
  "brand": "Samsung", "model": "UE40F6500",
  "path": "tv/samsung/tv-samsung-s1060.json",
  "size": 2310,
  "sha256": "62de65f2...",
  "source": "SmartIR", "license": "MIT", "verified": false,
  "buttons": 14 }
```

| Field | Meaning |
|---|---|
| `path` | File to download, relative to `profiles/`. |
| `size` | Exact file size in bytes. Check free LittleFS space before downloading. |
| `sha256` | Lowercase hex SHA-256 of the file bytes. Check it after downloading. |
| `buttons` | Number of buttons (not for A/C). |
| `engine`, `protocol` | A/C only: `irac` (tiny file, IRremoteESP8266 builds the code) or `table` (big file of stored codes). |
| `core` | Not for A/C: how many of the 15 main keys the profile has (power, volume up/down, mute, channel up/down, ok, the 4 arrows, menu or home, back or exit, input, the numbers). Used to rank search results. |
| `same` | Optional: the id of a profile of the same brand and type with exactly the same codes. The app shows the two as one result ("and 1 more model"). The profile itself is still complete and installable. |
| `file_type` | Optional: the profile file says `other` (and its id starts with `other-`), but its model number or keys show what it is, so `type` holds that guess. Since IR-72 B38 the profile is listed under that type everywhere: `all.json`, `index/<type>.json`, its brand file and the counts in `index.json`. `index/other.json` also keeps it at the end of its `profiles`, with the same `type` and `file_type`, because the firmware looks a profile up by id in `index/<id prefix>.json`; a search by type there skips it, and the `other` counts and brand files leave it out. |

`name`, `brand` and `model` in the index are cleaned by `grc_ir.py index`
(IR-66); the profile files are not changed:

- the brand is not repeated (`Samsung Samsung TV Full` becomes `Samsung TV Full`,
  `SonyTV 1` becomes model `TV 1`);
- one spelling per brand (`PolkAudio` and `Polk Audio` become the more used one,
  `SAMSUNG` becomes `Samsung`; short ones like `JVC` stay);
- `Unknown`, `Unknown Model` and the like become an empty model.

The `id` and `path` never change, so installed remotes and old apps and
firmware keep working. `verified` is `true` only for a profile someone
tested on a real device (set it in the profile file, then rebuild the
index).

Brand folders and per-brand index files are named by the brand slug
(lowercase, `[a-z0-9-]`). A slug that Windows reserves as a device name
(`con`, `prn`, `aux`, `nul`, `com1`-`com9`, `lpt1`-`lpt9`) gets `-brand`
added, so the AUX brand lives in `ac/aux-brand/` and `index/ac/aux-brand.json`.
Find a brand by its `brand` or `slug` field, never by building the path from
the brand name. `scripts/check_windows_paths.py` (run in CI) rejects any path
Windows cannot check out.

### 6f. What fits on the device

LittleFS is about 900 KB on the ESP32 test board (`huge_app.csv`) and 2 MB
on the NodeMCU (`eagle.flash.4m2m.ld`).

| Type | Profiles | Typical file | Largest |
|---|---|---|---|
| tv, audio, settop, video, projector, light, fan, other | 2,842 | 2 to 4 KB | 141 KB |
| ac, `engine: irac` | 29 | under 1 KB | 1 KB |
| ac, `engine: table` | 405 | about 86 KB | 3 MB |

So an ESP32 holds a couple of hundred TV/audio profiles, or about 8 typical
table A/Cs. 13 table A/C files are over 900 KB and can't be stored on the
ESP32 board at all (72 are over 200 KB). Prefer an `irac` profile when one
fits the A/C. Read table files with the filter in section 4.

## 7. Folder layout

```
profiles/
  FORMAT.md        this file
  SOURCES.md       where the codes come from, licences, what we left out
  index.json       types (section 6a)
  index/           per-type, per-brand and full indexes (section 6)
  ident/           code index for Find my remote (section 8)
  <type>/<brand>/<id>.json   one profile per file
  LICENSES/        licence texts and terms of imported data
scripts/ir_profiles/grc_ir.py   converter and validator (not shipped to the ESP)
```

The folders are only for people browsing the repo. On the ESP, profiles live
flat in LittleFS as `/p/<id>.json` (firmware `PROFILE_DIR`), so copy the
`<id>.json` files you want, without their folders.

## 8. Code index for "Find my remote" (`ident/`)

The phone app finds a remote from one key press: the device learns the key
(`learn` with `save:false`), the app looks the code up here and suggests the
profiles that have it. `scripts/ir_profiles/ident_index.py profiles`
rebuilds the folder from `index/all.json` (same input, same files; never edit
by hand).

### 8a. Keys

A code key is `PROTOCOL:bits:VALUE`, upper-case hex with no `0x` and no
leading zeros, for example `NEC:32:20DF10EF`. The RC5 / RC5X toggle bit
(`0x800`) and the RC6 toggle bit (`0x10000` for 20 bits, `0x8000` for 32 and
36 bits) are cleared first, like the firmware's learn check.

An address key has the same form with only the device address part of the
code, for profiles whose exact key isn't stored:

| Protocol | Address |
|---|---|
| NEC, SAMSUNG, LG (32 bits) | `value >> 16` |
| SONY 12 / 15 / 20 bits | low 5 / 8 / 13 bits |
| RC5, RC5X | `(value >> 6) & 0x1F` |
| RC6 20 bits | `(value >> 8) & 0xFF` |
| RC6 32 / 36 bits, JVC 16 bits | `value >> 8` |
| PANASONIC 48 bits | `value >> 16` |

Raw buttons are indexed when their timings decode as a 32-bit NEC or SAMSUNG
frame. Every other raw button gets the key the firmware gives a signal it
can't decode, `UNKNOWN:0:<hash>` (for example `UNKNOWN:0:A74FC99B`):
IRremoteESP8266's `decodeHash()`, FNV-1 (offset `0x811C9DC5`, prime
`0x01000193`, multiply then XOR) over each duration compared with the one two
steps later (0 if shorter than 80 %, 2 if the earlier one is shorter than 80 %
of it, else 1). Only the first frame counts, up to the first space of 50 ms
or more (the firmware's capture timeout), and a frame needs at least 11
durations. The phone computes the same hash from the raw array that `learn`
returns, so the firmware sends no extra field.

A/C state frames are not indexed: a learned A/C protocol that
IRremoteESP8266 knows goes straight to `ac_set`.

### 8b. Files

All files are compact JSON, at most 50 KB each.

`ident/meta.json`:

```json
{"format":"grc-ir-ident","version":1,"hash":"fnv1a32",
 "code_shards":231,"addr_shards":7,"name_shards":21,"codes":50070,"addresses":1604,
 "content":"90d01881940869e2","profiles":8268,...}
```

`ident/c<N>.json` (code shard N):

```json
{"format":"grc-ir-ident","version":1,"kind":"code","shard":12,
 "codes":{"NEC:32:20DF10EF":[["tv-lg-s1060",["power"]],...]}}
```

`ident/a<N>.json` (address shard N, at most 300 ids per address):

```json
{"format":"grc-ir-ident","version":1,"kind":"address","shard":3,
 "addresses":{"NEC:32:20DF":["tv-lg-s1060",...]}}
```

`ident/n<N>.json` (name shard N, to show results without the 1 MB
`index/all.json`):

```json
{"format":"grc-ir-ident","version":1,"kind":"name","shard":5,
 "names":{"tv-lg-s1060":["LG 42LB5500","tv","LG","tv/lg/tv-lg-s1060.json"]}}
```

The shard of a key is `fnv1a32(key) % code_shards` (or `addr_shards`, or
`name_shards` for a profile id), with
FNV-1a 32-bit over the key's UTF-8 bytes (offset `0x811C9DC5`, prime
`0x01000193`). `content` changes whenever any shard changes, so the app can
cache shards per `content`.

One code can be in many brands (makers share codes), so the app shows the
results as suggestions, never as "this is your remote".

### 8c. Guided setup (IR-63)

"Add remote" asks for named keys in a fixed order (TV and set-top box:
Power, Vol+, OK; fan: Power, Speed+, Timer; A/C: one key) and matches the
button name as well as the code, after folding names that mean the same
(`power_on`, `on_off` -> `power`; `volume_up` -> `vol_up`; `enter`, `select`
-> `ok`). If no profile has the key under that name, the code alone counts.
`ident_index.py profiles --guided` measures it on the library. After a
suggestion fails, the app lists the same brand's profiles of the chosen
type from `index/<type>/<brand>.json`, most buttons first.
