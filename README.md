**Polski** | [English](README.en.md)

# Domofon Proel PC255 w Zigbee

Unifon **Proel PC255S** podłączony do **Home Assistanta** przez Zigbee. Zgłasza każdy
dzwonek, otwiera drzwi na polecenie i odróżnia dzwonek od pisku, który unifon wydaje, gdy
ktoś wchodzi na klatkę kodem mieszkania.

Sterownikiem jest termometr **Xiaomi LYWSD03MMC** z wsadem
[pvvx/ZigbeeTLc](https://github.com/pvvx/ZigbeeTLc) w wersji bez wyświetlacza. Z unifonem
łączą go trzy małe moduły z transoptorami. Magistrali budynku nic nie dotyka.

> **Projekt bazuje na [Miwi-Urmet](https://github.com/dziobaasty131/miwi-urmet-1132-620-zigbee-home-assistant)
> autorstwa dziobaasty131.** Tamten projekt robi to samo dla unifonu Urmet 1132/620 i to
> od niego pochodzą: pomysł, przypisanie pinów P8/P9/P7, stopnie wyjściowe na transoptorach
> i BC547 oraz patche, które robią z ZigbeeTLc sterownik domofonu. To repozytorium
> przenosi go na Proel PC255 i dokłada osiem własnych patchy. Szczegóły w sekcji
> [Podziękowania](#podziękowania).

| | |
|---|---|
| Wykrywanie dzwonka | `binary_sensor.*_occupancy` włącza się 0,6 s po początku dzwonka i gaśnie 3 s po jego końcu |
| Zdalne otwieranie | `switch.*` ON: podniesienie słuchawki, czekanie, aż dzwonek ucichnie, 5 kliknięć przycisku otwierania, odłożenie słuchawki |
| Wejście na kod | `binary_sensor.*_opened_by_code` włącza się na 3 s, gdy ktoś otworzy drzwi kodem mieszkania |
| Powiadomienie na telefon | przykładowa automatyzacja HA wysyła powiadomienie z przyciskiem **Otwórz drzwi** |
| Zmierzone | dzwonek cichnie 0,5 s po „podniesieniu słuchawki”, cała sekwencja otwierania trwa 5,2 s |

## Spis treści

- [Jak to działa](#jak-to-działa)
- [Sprzęt](#sprzęt)
- [Wsad](#wsad)
- [Wgrywanie](#wgrywanie)
- [Zigbee2MQTT](#zigbee2mqtt)
- [Home Assistant](#home-assistant)
- [Czego się nauczyliśmy](#czego-się-nauczyliśmy)
- [Kompilacja wsadu](#kompilacja-wsadu)
- [Zawartość repozytorium](#zawartość-repozytorium)
- [Podziękowania](#podziękowania)
- [Licencja](#licencja)

## Jak to działa

```mermaid
flowchart LR
    subgraph PC255["Unifon Proel PC255S"]
        GD["pady GD<br/>ton dzwonka"]
        HOOK["widełki<br/>B4–B5"]
        SW1["przycisk otwierania SW1<br/>C1–C2"]
    end
    subgraph MODS["moduły z transoptorami"]
        M1["moduł 1<br/>PC817 + BYD11J"]
        M2["moduł 2<br/>PC817 → BC547"]
        M3["moduł 3<br/>2× PC817"]
    end
    subgraph LYW["LYWSD03MMC, ZigbeeTLc bez LCD"]
        P8["wejście P8"]
        P9["wyjście P9"]
        P7["wyjście P7"]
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
    HA --> PHONE["powiadomienie na telefon<br/>z przyciskiem Otwórz drzwi"]
```

Strona termometru i strona domofonu łączą się wyłącznie światłem wewnątrz transoptorów
PC817. Do zacisków magistrali U+ / U− nic nie jest podłączone.

**Dzwonek i otwieranie z telefonu:**

```mermaid
sequenceDiagram
    participant V as Gość na dole
    participant C as Centrala CD1803
    participant H as Unifon PC255
    participant T as Termometr
    participant HA as Home Assistant
    participant P as Telefon
    V->>C: wybiera numer mieszkania
    C->>H: ton dzwonka 1,3 / 3,1 kHz
    H->>T: impulsy na P8 (z GD)
    Note over T: sygnał trwa 0,6 s, więc to dzwonek
    T->>HA: occupancy on, szybkie odpytywanie przez 60 s
    HA->>P: powiadomienie z przyciskiem Otwórz drzwi
    P->>HA: Otwórz drzwi
    HA->>T: switch ON
    T->>H: P9 podnosi wirtualną słuchawkę (B4–B5)
    H-->>C: linia obciążona, połączenie odebrane, dzwonek cichnie
    Note over T: 1,2 s ciszy
    T->>H: P7 klika przycisk otwierania 5 razy
    C->>V: elektrozaczep zwolniony
    T->>H: słuchawka odłożona, switch wraca na OFF
```

## Sprzęt

| Część | Uwagi |
|---|---|
| Proel PC255S V1.1 | cyfrowy unifon w systemie z centralą Proel CD1803; płytka jednostronna, bez mikrokontrolera (dekoder adresu 74HC40103 + HEF4093) |
| Xiaomi LYWSD03MMC | testowany na rewizji **B1.5**; sterownik LCD (U2) zostaje na płytce, wsad go nie uruchamia |
| koszyk na 2 baterie AAA | 3 V dla termometru i diod w modułach, zamiast CR2032 |
| PC817C ×4, BC547 ×3, BYD11J ×1 | transoptory, tranzystory, szybka dioda |
| 1 kΩ ×1, 220 Ω ×3, 2,2 kΩ ×2 | rezystory |
| płytka uniwersalna, cienki przewód | układ poniżej mieści się na 22 × 16 oczkach |

### Połączenia

| Moduł | Strona domofonu | Strona termometru | Działanie |
|---|---|---|---|
| 1. Dzwonek | GD (2 otworki) | P8, GND | GD → 1 kΩ → dioda PC817 (BYD11J przeciwrównolegle); tranzystor ściąga P8 do GND przy każdym impulsie tonu |
| 2. Widełki | B5 (+), B4 (−) | P9, +3V, GND | P9 → BC547 → dioda PC817; transoptor steruje BC547 po stronie domofonu (Darlington), który zwiera B5–B4 jak podniesiona słuchawka |
| 3. Otwieranie | C1, C2 (SW1) | P7, +3V, GND | P7 → BC547 → diody dwóch PC817; ich wyjścia są wpięte przeciwrównolegle na SW1 |

Pady termometru: **P8** = PA6 (wejście dzwonka), **P9** = PC4 (widełki), **P7** = PD7
(otwieranie), **Reset** = PA5 (przycisk parowania).

<table>
<tr>
<td><img src="docs/img/module1-ring.png" alt="Moduł 1: wykrywanie dzwonka"></td>
<td><img src="docs/img/module2-hook.png" alt="Moduł 2: widełki, wersja 2"></td>
</tr>
<tr>
<td><img src="docs/img/module3-key.png" alt="Moduł 3: otwieranie"></td>
<td><img src="docs/img/perfboard-top.png" alt="Płytka uniwersalna, widok z góry"></td>
</tr>
</table>

Do wydruku:
- [schemat montażu](docs/schemat-montazu.pdf);
- [rozkład na płytce uniwersalnej](docs/montaz-na-plytce.pdf): widok z góry i od spodu,
  kolejność lutowania, test miernikiem przed podłączeniem;
- [karta pomiarów](docs/pomiary-pc255.pdf).

Wszystkie trzy generują skrypty w Pythonie leżące obok. `plytka.py` przy okazji sprawdza
rozkład: brak zwarć, każda sieć połączona, żadna ścieżka po stronie domofonu nie sąsiaduje
ze ścieżką termometru.

![Punkty pomiarowe na płytce PC255S V1.1](docs/pomiary-pc255.jpg)

### Pady GD wymagają mostka

GD to wyjście Proela na opcjonalny dodatkowy głośnik wywołania. Działa tylko wtedy, gdy
na płytce jest kondensator CMD7, a w większości unifonów go nie ma. Bez niego na GD nic nie
dociera. Wystarczy połączyć krótkim drucikiem górny otwór CM7 (wyjście C105) z dolnym
otworem CMD7 (ścieżka do GD). Fabryczny kondensator C105 (1 µF) odcina wtedy napięcie stałe
linii, więc moduł 1 widzi tylko dzwonek.

<p>
<img src="docs/mostek_spod.jpg" alt="Mostek CM7–CMD7, spód płytki" width="49%">
<img src="docs/mostek_wierzch.jpg" alt="Mostek CM7–CMD7, wierzch płytki" width="49%">
</p>

> [!CAUTION]
> Niczego nie podłączaj do U+ / U− ani do otworów tuż przy zworce RG. Jest tam magistrala
> budynku i napięcie stałe linii, które zasila wszystkie unifony w pionie.

## Wsad

ZigbeeTLc (pvvx, commit `c915b52`), na to pięć patchy Miwi-Urmet, a na to osiem patchy
z katalogu [`patches/`](patches):

| Patch | Co zmienia |
|---|---|
| 0001 | **Wersja bez wyświetlacza**: bez LCD i bez czujnika temperatury i wilgotności, dzięki czemu działa na rewizjach B1.5/B1.6, gdzie sterownik LCD siedzi na PD7/PB7 |
| 0002 | zostawia podciągnięcie na PB6, żeby nieużywany sterownik LCD pozostał w spoczynku |
| 0003 | **5 krótkich kliknięć przycisku otwierania** (0,3 s wciśnięty, 0,3 s puszczony) zamiast trzymania 4 s: w PC255 krótkie wciśnięcie otwiera drzwi, ale pojedyncze czasem nie łapie |
| 0004 | **P8 próbkowane przez 3 ms** po wybudzeniu: dzwonek to seria impulsów i pojedynczy odczyt może trafić w przerwę |
| 0005 | **Bez mrugania widełkami**: słuchawka zostaje podniesiona do końca otwierania; P8 ignoruje kliknięcia przycisku, które przenikają do toru dzwonka |
| 0006 | wpisy raportowania dla atrybutów, których wsad nie ma, są **pomijane** zamiast zatrzymywać wszystkie raporty (zostają w pamięci po aktualizacji z oryginalnego wsadu) |
| 0007 | **Dzwonek a pisk kodu**: sygnał na P8 trwający co najmniej 0,6 s to dzwonek; 0,1–0,6 s to pisk wejścia na kod, zgłaszany jako `presentValue` klastra genBinaryInput |
| 0008 | **Bez nowych zgłoszeń w trakcie otwierania**: dzwonek ani pisk kodu, który zacznie się, gdy słuchawka jest podniesiona, nie trafia do HA jako nowa wizyta; sekwencja dalej go słyszy i wie, kiedy dzwonek ucichł |

Sekwencja otwierania po poleceniu switch ON:

1. P9 w stan wysoki, czyli podniesienie wirtualnej słuchawki.
2. Czekanie, aż dzwonek ucichnie na 1,2 s (ale nie wcześniej niż 1 s po podniesieniu)
   albo minie 3 s.
3. Po 0,3 s pięć kliknięć na P7 (0,3 s wciśnięty, 0,3 s puszczony).
4. Po 0,5 s P9 w stan niski; przełącznik zgłasza OFF.

Jeśli dzwonka w ogóle nie było, otwieranie rusza 3 s po podniesieniu słuchawki. P8 jest
ignorowane od pierwszego kliknięcia do 3 s po odłożeniu słuchawki. Przed pierwszym
kliknięciem wsad słucha P8, żeby wiedzieć, kiedy dzwonek ucichł, ale nic, co tam usłyszy,
nie idzie do HA jako dzwonek ani pisk kodu (patch 0008). Wszystkie czasy to stałe
`DOMOFON_*` w `src/board_lyws03mmc.h` (patche 0003–0007).

Aktualny wsad leży w [`firmware/`](firmware):
- `Z03MMC_domofon_headless.bin`: pełny obraz;
- `1141-020a-20093001-Z03MMC_headless.zigbee`: plik OTA, wersja `20093001`.

`firmware/old/` przechowuje poprzednie wersje. Każdy katalog ma swój plik `SHA256SUMS`.
Wersji `20083001` nie ma: ten numer dostał wsad testowy, którego nie publikujemy.

## Wgrywanie

1. Wgraj na fabryczny LYWSD03MMC wsad Zigbee od pvvx narzędziem
   [TelinkMiFlasher](https://pvvx.github.io/ATC_MiThermometer/TelinkMiFlasher.html).
   Najpierw idzie wsad BLE, potem obraz Zigbee `Z03MMC` z listy. Nowsze egzemplarze
   wymagają najpierw klucza urządzenia z aplikacji Mi Home; szczegóły w instrukcji pvvx.
2. Skopiuj [`zigbee2mqtt/domofon.mjs`](zigbee2mqtt/domofon.mjs) do katalogu
   `data/external_converters/` Zigbee2MQTT, zrestartuj Zigbee2MQTT i sparuj termometr.
3. We frontendzie Zigbee2MQTT otwórz stronę OTA i wgraj plik `.zigbee` z `firmware/`.
   Po aktualizacji urządzenie przedstawia się jako `DOMOFON-z`.

Wsady starsze niż `20073001` przestawały zgłaszać zajętość, gdy w tabeli raportowania
zostały wpisy temperatury z oryginalnego wsadu. Trzeba było wtedy usunąć urządzenie
z Zigbee2MQTT, przytrzymać przycisk przez 7 s (reset Zigbee) i sparować je od nowa.
Patch 0006 sprawia, że to już niepotrzebne.

## Zigbee2MQTT

Użyj [`zigbee2mqtt/domofon.mjs`](zigbee2mqtt/domofon.mjs) zamiast konwertera Miwi-Urmet.
Ten wsad nie wysyła temperatury, więc o dostępności urządzenia świadczą raporty baterii,
wysyłane co najwyżej co 5 minut.

| Encja | Znaczenie |
|---|---|
| `occupancy` | dzwonek (P8 aktywne przez co najmniej 0,6 s) |
| `state` | ON uruchamia sekwencję otwierania; po jej końcu urządzenie samo wraca na OFF |
| `opened_by_code` | słychać było pisk wejścia na kod; włącza się na 3 s, około 3 s po pisku |
| `battery`, `voltage` | stan baterii |

`opened_by_code` jest wysyłany bezpośrednio do koordynatora, więc nie wymaga wiązania ani
konfiguracji raportowania. Po podmianie konwertera wystarczy restart Zigbee2MQTT.

## Home Assistant

[`homeassistant/powiadomienie-o-dzwonku.yaml`](homeassistant/powiadomienie-o-dzwonku.yaml)
to przykładowa automatyzacja, która:

- przy każdym dzwonku wysyła na iPhone'a pilne powiadomienie z dźwiękiem dzwonka do drzwi,
  ale tylko do osób, które są w domu;
- daje przycisk **Otwórz drzwi** (przytrzymaj powiadomienie albo ściągnij baner w dół),
  działający przez 60 s;
- kasuje powiadomienie po otwarciu albo po 60 s; kolejny dzwonek wysyła nowe.

Podmień nazwy `person.*` i `notify.mobile_app_*` na swoje. Żeby warunek „w domu” działał
poprawnie, aplikacja Home Assistant na każdym telefonie musi mieć dostęp do lokalizacji
ustawiony na „Zawsze”.

## Czego się nauczyliśmy

- **Na GD nie ma sygnału.** Pady są martwe bez opcjonalnego kondensatora CMD7. Pomaga
  mostek CM7–CMD7 opisany wyżej.
- **Dzwonek tylko zmieniał ton, a drzwi się nie otwierały.** Sam transoptor PC817 nie
  przepuszcza dość prądu, żeby centrala uznała słuchawkę za podniesioną. Miwi opisał
  dokładnie ten sam problem, dlatego moduł widełek ma tranzystor BC547 w układzie
  Darlingtona. B5 to plus linii. Przycisk otwierania działa na samych transoptorach.
- **Dzwonek nie zawsze był wykrywany.** Dzwonek to ton 1,3/3,1 kHz, więc P8 widzi impulsy
  po 0,15–0,4 ms i pojedynczy odczyt po wybudzeniu może je przegapić (patch 0004).
- **Otwieranie wyglądało jak drugi dzwonek.** Kliknięcia przycisku docierają do P8 przez
  tor dzwonka, więc na czas otwierania P8 jest maskowane (patch 0005).
- **Wejście na kod wyglądało jak dzwonek.** Pisk kodu to ten sam ton, tylko trwa około
  0,4 s, więc wsad rozróżnia je po długości (patch 0007).
- **Wejście na kod w trakcie otwierania wyglądało jak druga wizyta.** Kurier zadzwonił,
  anulował i wpisał kod akurat wtedy, gdy otwieraliśmy z HA. Pisk tuż po podniesieniu
  słuchawki poszedł do HA jako nowy dzwonek (patch 0008).
- **Potwierdzenie otwarcia nie dociera do P8.** Po otwarciu przyciskiem centrala gra ton
  około 1,5–2 s, ale na poziomie rozmowy, słyszalny tylko przy uchu. Transoptor łapie
  głośny dzwonek (impulsy 1,75 s co około 3,7 s) i pisk kodu (0,39 s), tego tonu nie.
- **Po aktualizacji z oryginalnego wsadu zajętość przestała się zgłaszać.** W pamięci
  zostały wpisy raportowania temperatury z oryginału (patch 0006).
- **LYWSD03MMC B1.5/B1.6.** Sterownik LCD używa PD7 (P7) i PB7. Wsad bez wyświetlacza nigdy
  go nie uruchamia, więc układ U2 może zostać na płytce.

## Kompilacja wsadu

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

Przed ponowną kompilacją usuń katalog `build/`. Obraz zawiera datę kompilacji
(`__DATE__`), więc kompilacja z datą wsadu z `firmware/` (`"Dec  7 2026"`) daje pliki
identyczne bit w bit z `firmware/SHA256SUMS`. To samo środowisko odtwarza bit w bit
opublikowany wsad Miwi-Urmet, jeśli `__DATE__` to `"Nov 12 2026"`.

## Zawartość repozytorium

| Ścieżka | Zawartość |
|---|---|
| `patches/` | osiem patchy wsadu (nakładane po patchach Miwi-Urmet) |
| `firmware/` | aktualny wsad (`.bin` i plik OTA `.zigbee`) z sumami SHA-256; w `old/` poprzednie wersje |
| `zigbee2mqtt/domofon.mjs` | zewnętrzny konwerter Zigbee2MQTT |
| `homeassistant/` | przykładowa automatyzacja powiadomień |
| `docs/` | schemat montażu, rozkład na płytce i karta pomiarów do druku, skrypty, które je generują, zdjęcia płytki |

## Podziękowania

- **[Miwi-Urmet](https://github.com/dziobaasty131/miwi-urmet-1132-620-zigbee-home-assistant)**
  autorstwa dziobaasty131 (MIT): pierwotny projekt dla unifonu Urmet 1132/620. Pochodzą
  z niego pomysł, wejście dzwonka i stopnie wyjściowe, przypisanie P8/P9/P7 oraz patche
  wsadu, na których opiera się ta wersja.
- **[ZigbeeTLc](https://github.com/pvvx/ZigbeeTLc)** i
  **[TelinkMiFlasher](https://github.com/pvvx/ATC_MiThermometer)** autorstwa pvvx: wsad
  Zigbee dla termometrów na układach Telink i narzędzie do jego wgrywania.
- **Telink Semiconductor**: Zigbee SDK dołączone do ZigbeeTLc (Apache-2.0).

## Licencja

Patche, konwerter, dokumentacja i skrypty z tego repozytorium są udostępnione na
[licencji MIT](LICENSE). Obrazy wsadu w `firmware/` zawierają też ZigbeeTLc, zmiany
Miwi-Urmet i SDK Telinka, każde na własnej licencji. Szczegóły w pliku
[THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
