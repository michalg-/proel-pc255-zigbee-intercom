# Proel PC255 Zigbee intercom

Turn a **Proel PC255S** intercom handset into a Zigbee device for **Home Assistant**. It
reports every ring, opens the door on request, and tells a ring apart from the beep the
handset plays when someone enters with the flat's door code.

The controller is a **Xiaomi LYWSD03MMC** thermometer running a headless build of
[pvvx/ZigbeeTLc](https://github.com/pvvx/ZigbeeTLc). Three small optocoupler modules
connect it to the handset, and the building bus is never touched.

> **Based on [Miwi-Urmet](https://github.com/dziobaasty131/miwi-urmet-1132-620-zigbee-home-assistant)
> by dziobaasty131.** That project did this for the Urmet 1132/620 handset: the idea, the
> P8/P9/P7 wiring, the optocoupler and BC547 output stages, and the firmware patches that
> turn ZigbeeTLc into an intercom controller. This repository ports it to the Proel PC255
> and adds seven patches on top of it. See [Credits](#credits).

| | |
|---|---|
| Ring detection | `binary_sensor.*_occupancy` goes on 0.6 s into a ring and off 3 s after it ends |
| Remote door opening | `switch.*` ON: lift the handset, wait until the ring stops, click the door key 5×, hang up |
| Door code entry | `binary_sensor.*_opened_by_code` turns on for 3 s when the door is opened with the flat's code |
| Phone notification | an example Home Assistant automation sends a notification with an **Open door** button |
| Measured | the ring stops 0.5 s after the virtual hook lifts; the whole open sequence takes 5.2 s |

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
    subgraph LYW["LYWSD03MMC, ZigbeeTLc headless"]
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

The thermometer side and the intercom side are joined only by the light inside the PC817s.
Nothing is connected to the bus terminals U+ / U−.

**A ring, opened from the phone:**

```mermaid
sequenceDiagram
    participant V as Visitor downstairs
    participant C as Central CD1803
    participant H as PC255 handset
    participant T as Thermometer
    participant HA as Home Assistant
    participant P as Phone
    V->>C: dials the flat
    C->>H: ring tone, 1.3 / 3.1 kHz
    H->>T: pulses on P8 (from GD)
    Note over T: active for 0.6 s, so it is a ring
    T->>HA: occupancy on, fast polling for 60 s
    HA->>P: notification with Open door
    P->>HA: Open door
    HA->>T: switch ON
    T->>H: P9 lifts the virtual hook (B4–B5)
    H-->>C: line loaded, call answered, ring stops
    Note over T: 1.2 s of silence
    T->>H: P7 clicks the door key 5 times
    C->>V: door strike released
    T->>H: hook down, switch back OFF
```

## Hardware

| Part | Notes |
|---|---|
| Proel PC255S V1.1 | digital handset on a Proel CD1803 system; single-sided PCB, no microcontroller (74HC40103 address decoder + HEF4093) |
| Xiaomi LYWSD03MMC | tested on HW **B1.5**; the LCD controller (U2) stays on the board, the build never starts it |
| 2×AAA battery holder | 3 V for the thermometer and the module LEDs; it replaces the CR2032 |
| PC817C ×4, BC547 ×3, BYD11J ×1 | optocouplers, transistors, fast diode |
| 1 kΩ ×1, 220 Ω ×3, 2.2 kΩ ×2 | resistors |
| perfboard, thin wire | the layout below fits in 22 × 16 holes |

### Wiring

| Module | Intercom side | Thermometer side | What it does |
|---|---|---|---|
| 1. Ring | GD (2 holes) | P8, GND | GD → 1 kΩ → PC817 LED (BYD11J antiparallel); the transistor pulls P8 to GND on every tone pulse |
| 2. Hook | B5 (+), B4 (−) | P9, +3V, GND | P9 → BC547 → PC817 LED; the PC817 drives a BC547 on the intercom side (Darlington), which shorts B5–B4 like a lifted handset |
| 3. Door key | C1, C2 (SW1) | P7, +3V, GND | P7 → BC547 → two PC817 LEDs; their outputs sit antiparallel across SW1 |

Thermometer pads: **P8** = PA6 (ring input), **P9** = PC4 (hook), **P7** = PD7 (door key),
**Reset** = PA5 (pairing button).

<table>
<tr>
<td><img src="docs/img/module1-ring.png" alt="Module 1: ring input"></td>
<td><img src="docs/img/module2-hook.png" alt="Module 2: hook, rev. 2"></td>
</tr>
<tr>
<td><img src="docs/img/module3-key.png" alt="Module 3: door key"></td>
<td><img src="docs/img/perfboard-top.png" alt="Perfboard layout, top view"></td>
</tr>
</table>

The drawings are in Polish, because they were printed for the bench. The
[wiring schematic](docs/schemat-montazu.pdf), the [perfboard layout](docs/montaz-na-plytce.pdf)
(top and bottom views, soldering order, a meter test before connecting) and the
[measurement sheet](docs/pomiary-pc255.pdf) are generated by the Python scripts next to them.
`plytka.py` also checks the layout: no shorts, every net connected, and no intercom-side net
next to a thermometer-side one.

![Test points on the PC255S V1.1 board](docs/pomiary-pc255.jpg)

### The GD pads need a bridge

GD is Proel's output for an optional extra ring speaker. It is only live when the CMD7
capacitor is fitted, and on most handsets it is not. Without it, GD sees nothing. Bridge
the upper CM7 hole (the C105 output) to the lower CMD7 hole (the GD trace) with a short
wire. The factory C105 (1 µF) then blocks the line DC, so module 1 only sees the ring.

<p>
<img src="docs/mostek_spod.jpg" alt="CM7–CMD7 bridge, bottom side" width="49%">
<img src="docs/mostek_wierzch.jpg" alt="CM7–CMD7 bridge, top side" width="49%">
</p>

> [!CAUTION]
> Never connect anything to U+ / U− or to the holes right next to the RG jumper. They carry
> the building bus and the line DC, which powers every handset on the riser.

## Firmware

ZigbeeTLc (pvvx, commit `c915b52`), then the five Miwi-Urmet patches, then the seven
patches in [`patches/`](patches):

| Patch | What it changes |
|---|---|
| 0001 | **Headless build**: no LCD and no temperature/humidity sensor, so it runs on HW B1.5/B1.6, where the LCD controller sits on PD7/PB7 |
| 0002 | keeps the PB6 pull-up, so the unused LCD controller stays idle |
| 0003 | **Door key clicked 5×** (0.3 s down, 0.3 s up) instead of held for 4 s: a short press opens a PC255, but a single press is sometimes missed |
| 0004 | **P8 sampled for 3 ms** after a wake-up: the ring is a pulse train, and a single read can fall between pulses |
| 0005 | **No hook clicks**: the hook stays up until the key is done. P8 ignores the key clicks, which leak into the ring path |
| 0006 | reporting entries for attributes the build does not have are **skipped** instead of stopping all reports (stale entries remain after an OTA from the stock firmware) |
| 0007 | **Ring vs. code beep**: P8 bursts of at least 0.6 s are rings; 0.1–0.6 s bursts are the code-entry beep, reported as genBinaryInput `presentValue` |

The open sequence on the switch ON command:

1. P9 high, which lifts the virtual hook.
2. Wait until the ring has been quiet for 1.2 s (but at least 1 s after hook up), or until 3 s have passed.
3. After 0.3 s, click P7 five times (0.3 s down, 0.3 s up).
4. After 0.5 s, P9 low; the switch reports OFF.

If no ring was heard at all, the key is clicked 3 s after hook up. P8 is ignored from the
first key click until 3 s after hook down. All timings are `DOMOFON_*` constants in
`src/board_lyws03mmc.h` (see patches 0003–0007).

The current build is in [`firmware/`](firmware): `Z03MMC_domofon_headless.bin` (full image)
and `1141-020a-20073001-Z03MMC_headless.zigbee` (OTA file, version `20073001`).
`firmware/old/` keeps the earlier builds; each folder has its `SHA256SUMS`.

## Flashing

1. Flash a stock LYWSD03MMC to pvvx's Zigbee firmware with
   [TelinkMiFlasher](https://pvvx.github.io/ATC_MiThermometer/TelinkMiFlasher.html):
   first the BLE custom firmware, then the Zigbee `Z03MMC` image from its list. Newer units
   need the device key from the Mi Home app first; see pvvx's instructions.
2. Copy [`zigbee2mqtt/domofon.mjs`](zigbee2mqtt/domofon.mjs) to Zigbee2MQTT's
   `data/external_converters/`, restart Zigbee2MQTT, and pair the thermometer.
3. In the Zigbee2MQTT frontend, open the OTA page and upload the `.zigbee` file from
   `firmware/`. After the update the device reports itself as `DOMOFON-z`.

Builds before `20073001` stopped reporting occupancy when the reporting table still held
the stock firmware's temperature entries. The fix was to remove the device, hold the
button for 7 s (Zigbee reset) and pair it again. Patch 0006 makes that unnecessary.

## Zigbee2MQTT

Use [`zigbee2mqtt/domofon.mjs`](zigbee2mqtt/domofon.mjs), not the Miwi converter. This
build has no temperature reports, so battery reports (at most every 5 minutes) keep the
availability check alive.

| Expose | Meaning |
|---|---|
| `occupancy` | ring (P8 active for at least 0.6 s) |
| `state` | ON starts the open sequence; the device turns itself OFF when done |
| `opened_by_code` | the code-entry beep was heard; on for 3 s, about 3 s after the beep |
| `battery`, `voltage` | battery level |

`opened_by_code` is sent straight to the coordinator, so it needs no binding or reporting
setup: after updating the converter, a Zigbee2MQTT restart is enough.

## Home Assistant

[`homeassistant/ring-notification.yaml`](homeassistant/ring-notification.yaml) is an example
automation that does the following:

- sends a time-sensitive iPhone notification with a doorbell sound on every ring, but only
  to people who are at home;
- offers an **Open door** button (long-press the notification, or pull the banner down),
  which works for 60 s;
- clears the notification after the door opens or the 60 s run out; a new ring restarts it.

Replace the `person.*` and `notify.mobile_app_*` names with your own. The Companion app
on each phone needs location access set to *Always* for the at-home condition to be right.

## Lessons learned

- **No signal on GD.** The pads are dead without the optional CMD7 capacitor. Use the
  CM7–CMD7 bridge described above.
- **The ring only changed its tone and the door never opened.** A PC817 output alone does
  not pass enough current for the central to see the handset lifted. Miwi documented the
  same failure, which is why the hook module uses a BC547 Darlington. B5 is the plus side
  of the line. The door key works with optocouplers alone.
- **The ring was not always detected.** The ring is a 1.3/3.1 kHz tone, so P8 sees
  0.15–0.4 ms pulses, and a single read after a wake-up can miss them (patch 0004).
- **Opening the door looked like a second ring.** The key clicks reach P8 through the
  ring path, so P8 is masked while the key is used (patch 0005).
- **Entering with the door code looked like a ring.** The code beep is the same tone,
  only about 0.4 s long, so the firmware tells the two apart by duration (patch 0007).
- **Occupancy stopped reporting after an OTA from the stock firmware.** The NV reporting
  table kept the stock temperature entries (patch 0006).
- **LYWSD03MMC B1.5/B1.6.** The LCD controller uses PD7 (P7) and PB7. The headless build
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

Delete `build/` before a rebuild. The image embeds `__DATE__`, so a build on the same day
as `firmware/` (`"Dec  4 2026"`) matches `firmware/SHA256SUMS` bit for bit. The same setup
also rebuilds the published Miwi image bit for bit when `__DATE__` is `"Nov 12 2026"`.

## Repository layout

| Path | Contents |
|---|---|
| `patches/` | the seven firmware patches (apply after the Miwi-Urmet patches) |
| `firmware/` | current build (`.bin` and OTA `.zigbee`) with SHA-256 sums; `old/` keeps earlier builds |
| `zigbee2mqtt/domofon.mjs` | Zigbee2MQTT external converter |
| `homeassistant/` | example notification automation |
| `docs/` | printable wiring schematic, perfboard layout and measurement sheet (Polish), the Python scripts that generate them, board photos |

## Credits

- **[Miwi-Urmet](https://github.com/dziobaasty131/miwi-urmet-1132-620-zigbee-home-assistant)**
  by dziobaasty131 (MIT): the original project for the Urmet 1132/620. The concept, the
  ring and output stages, the P8/P9/P7 mapping and the firmware patches this port builds on
  all come from it.
- **[ZigbeeTLc](https://github.com/pvvx/ZigbeeTLc)** and
  **[TelinkMiFlasher](https://github.com/pvvx/ATC_MiThermometer)** by pvvx: the Zigbee
  firmware for Telink thermometers, and the tool that flashes them.
- **Telink Semiconductor**: the Zigbee SDK bundled with ZigbeeTLc (Apache-2.0).

## License

The patches, converter, documentation and scripts in this repository are released under
the [MIT License](LICENSE). The firmware images in `firmware/` also contain ZigbeeTLc,
the Miwi-Urmet changes and the Telink SDK, each under its own license; see
[THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
