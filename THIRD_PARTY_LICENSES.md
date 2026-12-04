# Kod zewnętrzny i licencje

[Licencja MIT](LICENSE) tego repozytorium obejmuje tylko jego własną pracę: patche
z `patches/`, konwerter Zigbee2MQTT, przykład dla Home Assistanta, dokumentację i skrypty,
które ją generują. Nie zastępuje licencji kodu opisanego niżej, a autorstwo tego kodu
pozostaje przy jego autorach.

Obrazy wsadu w `firmware/` (`*.bin`, `*.zigbee`) są skompilowane ze wszystkich trzech
poniższych źródeł razem z patchami z tego repozytorium.

## ZigbeeTLc

- Źródło: [pvvx/ZigbeeTLc](https://github.com/pvvx/ZigbeeTLc), commit
  [`c915b52`](https://github.com/pvvx/ZigbeeTLc/commit/c915b52).
- Licencja: liberalna licencja autora ZigbeeTLc, podobna do MIT, ale nie identyczna
  słowo w słowo. Tekst z [`LICENSE` w `c915b52`](https://github.com/pvvx/ZigbeeTLc/blob/c915b52/LICENSE)
  jest zachowany bez zmian w [`third_party/ZigbeeTLc.txt`](third_party/ZigbeeTLc.txt).

## Patche domofonu Miwi-Urmet

- Źródło: [dziobaasty131/miwi-urmet-1132-620-zigbee-home-assistant](https://github.com/dziobaasty131/miwi-urmet-1132-620-zigbee-home-assistant),
  katalog `firmware/patches/`. To pięć patchy nakładanych przed patchami z tego repozytorium.
- Licencja: MIT, Copyright (c) 2026 dziobaasty. Pełny tekst w
  [`third_party/MIT-Miwi-Urmet.txt`](third_party/MIT-Miwi-Urmet.txt).

Z tego projektu pochodzi też koncepcja sprzętu: wejście dzwonka na transoptorze, stopnie
wyjściowe PC817 + BC547 i przypisanie pinów P8/P9/P7.

## Telink Zigbee SDK

- Źródło: dołączone do ZigbeeTLc (`SDK_z/`), Copyright (c) Telink Semiconductor (Shanghai) Co., Ltd.
- Licencja: Apache License 2.0. Pełny tekst w
  [`third_party/Apache-2.0-Telink-Zigbee-SDK.txt`](third_party/Apache-2.0-Telink-Zigbee-SDK.txt),
  skopiowany z `SDK_z/LICENSE.txt` w ZigbeeTLc.
