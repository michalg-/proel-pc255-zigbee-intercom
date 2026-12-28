[Polski](README.md) | **English**

# Proel PC255 Zigbee intercom

A **Proel PC255S** intercom handset connected to **Home Assistant** over Zigbee. It reports
every ring, opens the door on request, and tells a ring apart from the beep the handset
plays when someone enters the building with the flat's door code.

The controller is a **Xiaomi LYWSD03MMC** thermometer running a headless (no display) build
of [pvvx/ZigbeeTLc](https://github.com/pvvx/ZigbeeTLc). Three small optocoupler modules
connect it to the handset. Nothing touches the building bus.

> **Based on [Miwi-Urmet](https://github.com/dziobaasty131/miwi-urmet-1132-620-zigbee-home-assistant)
> by dziobaasty131.** That project does the same for the Urmet 1132/620 handset, and it is
> the source of the idea, the P8/P9/P7 pin mapping, the optocoupler and BC547 output stages,
> and the patches that turn ZigbeeTLc into an intercom controller. This repository ports it
> to the Proel PC255 and adds eight patches of its own. See [Credits](#credits).

| | |
|---|---|
| Ring detection | `binary_sensor.*_occupancy` turns on 0.6 s after a ring starts and off 3 s after it ends |
| Remote door opening | `switch.*` ON: lift the handset, wait until the ring stops, click the door key 5 times, hang up |
| Door code entry | `binary_sensor.*_opened_by_code` turns on for 3 s when someone opens the door with the flat's code |
| Phone notification | an example HA automation sends a notification with an **Open door** button |
| Measured | the ring stops 0.5 s after the "handset is lifted"; the whole open sequence takes 5.2 s |

## Contents

- [How it works](#how-it-works)
- [Hardware](#hardware)
- [Firmware](#firmware)
- [Flashing](#flashing)
- [Zigbee2MQTT](#zigbee2mqtt)
- [Home Assistant](#home-assistant)
- [Lessons learned](#lessons-learned)
- [Building the firmware](#building-the-firmware)
- [Repository layout](#repository-layout)
- [Credits](#credits)
- [License](#license)

## How it works

```mermaid
flowchart LR
    subgraph PC255["Proel PC255S handset"]
        GD["GD pads<br/>ring tone"]
        HOOK["hook switch<br/>B4–B5"]
        SW1["door key SW1<br/>C1–C2"]
    end
    subgraph MODS["optocoupler modules"]
        M1["module 1<br/>PC817 + BYD11J"]
        M2["module 2<br/>PC817 → BC547"]
        M3["module 3<br/>2× PC817"]
    end
    subgraph LYW["LYWSD03MMC, ZigbeeTLc without LCD"]
        P8["P8 input"]
        P9["P9 output"]
        P7["P7 output"]
        MCU["TLSR8251"]
    end
    GD --> M1 --> P8
    P9 --> M2 --> HOOK
    P7 --> M3 --> SW1
    P8 --- MCU
    P9 --- MCU
    P7 --- MCU
    MCU <-->|Zigbee| Z2M["Zigbee2MQTT<br/>domofon.mjs"]
    Z2M <-->|MQTT| HA["Home Assistant"]
    HA --> PHONE["phone notification<br/>with Open door button"]
```

The thermometer side and the intercom side are joined only by the light inside the PC817
optocouplers. Nothing is connected to the bus terminals U+ / U−.

**A ring, and opening the door from the phone:**

```mermaid
sequenceDiagram
    participant V as Visitor downstairs
    participant C as CD1803 central unit
    participant H as PC255 handset
    participant T as Thermometer
    participant HA as Home Assistant
    participant P as Phone
    V->>C: dials the flat number
    C->>H: ring tone, 1.3 / 3.1 kHz
    H->>T: pulses on P8 (from GD)
    Note over T: the signal lasts 0.6 s, so it is a ring
    T->>HA: occupancy on, fast polling for 60 s
    HA->>P: notification with Open door button
    P->>HA: Open door
    HA->>T: switch ON
    T->>H: P9 lifts the virtual handset (B4–B5)
    H-->>C: line loaded, call answered, ring stops
    Note over T: 1.2 s of silence
    T->>H: P7 clicks the door key 5 times
    C->>V: door strike released
    T->>H: handset down, switch back to OFF
```

## Hardware

| Part | Notes |
|---|---|
| Proel PC255S V1.1 | digital handset for systems with a Proel CD1803 central unit; single-sided PCB, no microcontroller (74HC40103 address decoder + HEF4093) |
| Xiaomi LYWSD03MMC | tested on hardware revision **B1.5**; the LCD controller (U2) stays on the board, the firmware never starts it |
| 2×AAA battery holder | 3 V for the thermometer and the module LEDs, replaces the CR2032 |
| PC817C ×4, BC547 ×3, BYD11J ×1 | optocouplers, transistors, fast diode |
| 1 kΩ ×1, 220 Ω ×3, 2.2 kΩ ×2 | resistors |
| perfboard, thin wire | the layout below fits in 22 × 16 holes |

### Wiring

| Module | Intercom side | Thermometer side | What it does |
|---|---|---|---|
| 1. Ring | GD (2 holes) | P8, GND | GD → 1 kΩ → PC817 LED (BYD11J antiparallel); the transistor pulls P8 to GND on every tone pulse |
| 2. Hook | B5 (+), B4 (−) | P9, +3V, GND | P9 → BC547 → PC817 LED; the optocoupler drives a BC547 on the intercom side (Darlington), which shorts B5–B4 like a lifted handset |
| 3. Door key | C1, C2 (SW1) | P7, +3V, GND | P7 → BC547 → LEDs of two PC817s; their outputs are wired antiparallel across SW1 |

Thermometer pads: **P8** = PA6 (ring input), **P9** = PC4 (hook), **P7** = PD7 (door key),
**Reset** = PA5 (pairing button).

<table>
<tr>
<td><img src="docs/img/module1-ring.png" alt="Module 1: ring detection"></td>
<td><img src="docs/img/module2-hook.png" alt="Module 2: hook, version 2"></td>
</tr>
<tr>
<td><img src="docs/img/module3-key.png" alt="Module 3: door key"></td>
<td><img src="docs/img/perfboard-top.png" alt="Perfboard, top view"></td>
</tr>
</table>

To print (all three are in Polish):
- [wiring schematic](docs/schemat-montazu.pdf);
- [perfboard layout](docs/montaz-na-plytce.pdf): top and bottom views, soldering order,
  a multimeter test before connecting;
- [measurement sheet](docs/pomiary-pc255.pdf).

All three are generated by the Python scripts next to them. `plytka.py` also checks the
layout: no shorts, every net connected, and no intercom-side track next to a
thermometer-side one.

![Test points on the PC255S V1.1 board](docs/pomiary-pc255.jpg)

### The GD pads need a bridge

GD is Proel's output for an optional extra ring speaker. It only works when the CMD7
capacitor is fitted, and most handsets don't have it. Without it, nothing reaches GD. The
fix is a short wire from the upper CM7 hole (the C105 output) to the lower CMD7 hole (the
track to GD). The factory C105 capacitor (1 µF) then blocks the line's DC voltage, so
module 1 only sees the ring.

<p>
<img src="docs/mostek_spod.jpg" alt="CM7–CMD7 bridge, bottom of the board" width="49%">
<img src="docs/mostek_wierzch.jpg" alt="CM7–CMD7 bridge, top of the board" width="49%">
</p>

> [!CAUTION]
> Don't connect anything to U+ / U− or to the holes right next to the RG jumper. They carry
> the building bus and the line's DC voltage, which powers every handset on the riser.

## Firmware

ZigbeeTLc (pvvx, commit `c915b52`), then the five Miwi-Urmet patches, then the eight
patches from [`patches/`](patches):

| Patch | What it changes |
|---|---|
| 0001 | **Headless build**: no LCD and no temperature/humidity sensor, so it runs on revisions B1.5/B1.6, where the LCD controller sits on PD7/PB7 |
| 0002 | keeps the pull-up on PB6, so the unused LCD controller stays idle |
| 0003 | **5 short clicks of the door key** (0.3 s down, 0.3 s up) instead of holding it for 4 s: on the PC255 a short press opens the door, but a single one is sometimes missed |
| 0004 | **P8 sampled for 3 ms** after a wake-up: the ring is a pulse train, and a single read can fall into a gap |
| 0005 | **No hook flicker**: the handset stays lifted until the door key is done; P8 ignores the key clicks, which leak into the ring path |
| 0006 | reporting entries for attributes the firmware doesn't have are **skipped** instead of stopping all reports (they stay in memory after an update from the original firmware) |
| 0007 | **Ring vs. code beep**: a signal on P8 lasting at least 0.6 s is a ring; 0.1–0.6 s is the code-entry beep, reported as `presentValue` of the genBinaryInput cluster |
| 0008 | **No new reports while opening**: a ring or code beep that starts while the handset is lifted doesn't reach HA as a new visit; the sequence still hears it and knows when the ring has stopped |

The open sequence after a switch ON command:

1. P9 goes high, which lifts the virtual handset.
2. Wait until the ring has been silent for 1.2 s (but at least 1 s after the lift), or
   until 3 s have passed.
3. After 0.3 s, five clicks on P7 (0.3 s down, 0.3 s up).
4. After 0.5 s, P9 goes low; the switch reports OFF.

If there was no ring at all, the clicks start 3 s after the handset is lifted. P8 is ignored
from the first click until 3 s after the handset is put down. Before the first click the
firmware listens to P8 to know when the ring has stopped, but nothing it hears there goes to
HA as a ring or a code beep (patch 0008). All timings are `DOMOFON_*` constants in
`src/board_lyws03mmc.h` (patches 0003–0007).

The current firmware is in [`firmware/`](firmware):
- `Z03MMC_domofon_headless.bin`: full image;
- `1141-020a-20093001-Z03MMC_headless.zigbee`: OTA file, version `20093001`.

`firmware/old/` keeps the previous versions. Each directory has its own `SHA256SUMS` file.
There is no version `20083001`: that number went to a test build that we don't publish.

## Flashing

1. Flash pvvx's Zigbee firmware onto a stock LYWSD03MMC with
   [TelinkMiFlasher](https://pvvx.github.io/ATC_MiThermometer/TelinkMiFlasher.html).
   The BLE firmware goes first, then the Zigbee `Z03MMC` image from the list. Newer units
   need the device key from the Mi Home app first; see pvvx's instructions for details.
2. Copy [`zigbee2mqtt/domofon.mjs`](zigbee2mqtt/domofon.mjs) to Zigbee2MQTT's
   `data/external_converters/` directory, restart Zigbee2MQTT and pair the thermometer.
3. In the Zigbee2MQTT frontend, open the OTA page and upload the `.zigbee` file from
   `firmware/`. After the update the device identifies itself as `DOMOFON-z`.

Firmware older than `20073001` stopped reporting occupancy when temperature entries from the
original firmware were left in the reporting table. The device then had to be removed from
Zigbee2MQTT, reset by holding the button for 7 s (Zigbee reset) and paired again. Patch 0006
makes this unnecessary.

## Zigbee2MQTT

Use [`zigbee2mqtt/domofon.mjs`](zigbee2mqtt/domofon.mjs) instead of the Miwi-Urmet
converter. This firmware doesn't send temperature, so the device's availability is judged by
its battery reports, sent at most every 5 minutes.

| Entity | Meaning |
|---|---|
| `occupancy` | ring (P8 active for at least 0.6 s) |
| `state` | ON starts the open sequence; the device goes back to OFF by itself when it ends |
| `opened_by_code` | the code-entry beep was heard; turns on for 3 s, about 3 s after the beep |
| `battery`, `voltage` | battery level |

`opened_by_code` is sent straight to the coordinator, so it needs no binding or reporting
setup. After replacing the converter, restarting Zigbee2MQTT is enough.

## Home Assistant

[`homeassistant/powiadomienie-o-dzwonku.yaml`](homeassistant/powiadomienie-o-dzwonku.yaml)
is an example automation (its comments and notification texts are in Polish) that:

- sends a time-sensitive iPhone notification with a doorbell sound on every ring, but only
  to people who are at home;
- adds an **Open door** button (`Otwórz drzwi` in the file; long-press the notification or
  pull the banner down), which works for 60 s;
- clears the notification after the door is opened or after 60 s; the next ring sends a new
  one.

Replace the `person.*` and `notify.mobile_app_*` names with your own. For the "at home"
condition to work correctly, the Home Assistant app on each phone needs location access set
to "Always".

## Lessons learned

- **There is no signal on GD.** The pads are dead without the optional CMD7 capacitor. The
  CM7–CMD7 bridge described above fixes it.
- **The ring only changed its tone and the door didn't open.** A PC817 optocoupler alone
  doesn't pass enough current for the central unit to see the handset as lifted. Miwi
  described exactly the same problem, which is why the hook module has a BC547 transistor in
  a Darlington arrangement. B5 is the positive side of the line. The door key works with
  optocouplers alone.
- **The ring wasn't always detected.** The ring is a 1.3/3.1 kHz tone, so P8 sees pulses of
  0.15–0.4 ms, and a single read after a wake-up can miss them (patch 0004).
- **Opening the door looked like a second ring.** The key clicks reach P8 through the ring
  path, so P8 is masked while the door is being opened (patch 0005).
- **Entering with the code looked like a ring.** The code beep is the same tone, only about
  0.4 s long, so the firmware tells them apart by duration (patch 0007).
- **Entering with the code during an opening looked like a second visit.** A courier rang,
  cancelled and typed the code just as we were opening the door from HA. The beep right
  after the handset was lifted went to HA as a new ring (patch 0008).
- **The opening confirmation doesn't reach P8.** After the door is opened with the key, the
  central unit plays a tone for about 1.5–2 s, but at conversation level, audible only with
  the handset at your ear. The optocoupler catches the loud ring (1.75 s pulses about every
  3.7 s) and the code beep (0.39 s), but this tone is too quiet for it.
- **Occupancy stopped being reported after an update from the original firmware.** The
  original's temperature reporting entries were left in memory (patch 0006).
- **LYWSD03MMC B1.5/B1.6.** The LCD controller uses PD7 (P7) and PB7. The headless firmware
  never starts it, so U2 can stay on the board.

## Building the firmware

```bash
git clone https://github.com/pvvx/ZigbeeTLc && cd ZigbeeTLc
git checkout -b domofon c915b52
git clone https://github.com/dziobaasty131/miwi-urmet-1132-620-zigbee-home-assistant ../miwi
git clone https://github.com/michalg-/proel-pc255-zigbee-intercom ../pc255
git am ../miwi/firmware/patches/*.patch ../pc255/patches/*.patch
docker run --rm --platform linux/amd64 -v "$PWD":/src -w /src ubuntu:24.04 bash -c '
  apt-get update -qq && apt-get install -y -qq make python3 unzip bzip2 &&
  make install && make -j8 VERSION_BIN=_domofon PROJECT_NAME=Z03MMC \
    POJECT_DEF="-DBOARD=BOARD_LYWSD03MMC -DUSE_DOMOFON=1" \
    ZNAME="DIY:DOMOFON-z" PYTHON=python3 BIN_PATH=./out_domofon'
```

Delete the `build/` directory before rebuilding. The image contains the build date
(`__DATE__`), so a build with the date of the firmware in `firmware/` (`"Dec  7 2026"`)
produces files that match `firmware/SHA256SUMS` bit for bit. The same environment reproduces
the published Miwi-Urmet firmware bit for bit when `__DATE__` is `"Nov 12 2026"`.

## Repository layout

| Path | Contents |
|---|---|
| `patches/` | eight firmware patches (applied after the Miwi-Urmet patches) |
| `firmware/` | current firmware (`.bin` and the `.zigbee` OTA file) with SHA-256 sums; previous versions in `old/` |
| `zigbee2mqtt/domofon.mjs` | Zigbee2MQTT external converter |
| `homeassistant/` | example notification automation |
| `docs/` | printable wiring schematic, perfboard layout and measurement sheet (in Polish), the scripts that generate them, board photos |

## Credits

- **[Miwi-Urmet](https://github.com/dziobaasty131/miwi-urmet-1132-620-zigbee-home-assistant)**
  by dziobaasty131 (MIT): the original project for the Urmet 1132/620 handset. The idea, the
  ring input and output stages, the P8/P9/P7 mapping and the firmware patches this version
  builds on come from it.
- **[ZigbeeTLc](https://github.com/pvvx/ZigbeeTLc)** and
  **[TelinkMiFlasher](https://github.com/pvvx/ATC_MiThermometer)** by pvvx: the Zigbee
  firmware for Telink-based thermometers and the tool for flashing it.
- **Telink Semiconductor**: the Zigbee SDK bundled with ZigbeeTLc (Apache-2.0).

## License

The patches, converter, documentation and scripts in this repository are released under the
[MIT License](LICENSE). The firmware images in `firmware/` also contain ZigbeeTLc, the
Miwi-Urmet changes and the Telink SDK, each under its own license. Details are in
[THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) (in Polish).
