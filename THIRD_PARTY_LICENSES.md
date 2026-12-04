# Third-party code and licenses

The [MIT License](LICENSE) of this repository covers only its own work: the patches in
`patches/`, the Zigbee2MQTT converter, the Home Assistant example, the documentation and
the scripts that generate it. It does not replace the licenses of the code below, and the
authorship of that code stays with its authors.

The firmware images in `firmware/` (`*.bin`, `*.zigbee`) are compiled from all three of
the following, together with this repository's patches.

## ZigbeeTLc

- Source: [pvvx/ZigbeeTLc](https://github.com/pvvx/ZigbeeTLc), commit
  [`c915b52`](https://github.com/pvvx/ZigbeeTLc/commit/c915b52)
- License: a permissive license by the ZigbeeTLc author, similar to (but not word for word)
  MIT. The text from [`LICENSE` at `c915b52`](https://github.com/pvvx/ZigbeeTLc/blob/c915b52/LICENSE)
  is kept unchanged in [`LICENSES/ZigbeeTLc.txt`](LICENSES/ZigbeeTLc.txt).

## Miwi-Urmet intercom patches

- Source: [dziobaasty131/miwi-urmet-1132-620-zigbee-home-assistant](https://github.com/dziobaasty131/miwi-urmet-1132-620-zigbee-home-assistant)
  (`firmware/patches/`, five patches applied before the ones in this repository)
- License: MIT, Copyright (c) 2026 dziobaasty. Full text in
  [`LICENSES/MIT-Miwi-Urmet.txt`](LICENSES/MIT-Miwi-Urmet.txt).

The hardware concept of this port (optocoupler ring input, PC817 + BC547 output stages,
the P8/P9/P7 mapping) also comes from that project.

## Telink Zigbee SDK

- Source: bundled with ZigbeeTLc (`SDK_z/`), Copyright (c) Telink Semiconductor (Shanghai) Co., Ltd.
- License: Apache License 2.0. Full text in
  [`LICENSES/Apache-2.0-Telink-Zigbee-SDK.txt`](LICENSES/Apache-2.0-Telink-Zigbee-SDK.txt)
  (copied from `SDK_z/LICENSE.txt` in ZigbeeTLc).
