# Generic Realtek Switch — Home-Assistant-Integration

[![hacs_badge](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://github.com/hacs/integration)
[![GitHub Release](https://img.shields.io/github/v/release/brunoz78/generic_realtek_switch_ha)](https://github.com/brunoz78/generic_realtek_switch_ha/releases)
[![Validate](https://github.com/brunoz78/generic_realtek_switch_ha/actions/workflows/validate.yml/badge.svg)](https://github.com/brunoz78/generic_realtek_switch_ha/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![HA Version](https://img.shields.io/badge/Home%20Assistant-2024.1%2B-blue)](https://www.home-assistant.io/)

🇬🇧 [English](README.md) · 🇩🇪 Deutsch

Überwache Managed Switches mit Realtek-Chip direkt in Home Assistant — **ohne zusätzliche App, ohne Docker, ohne Zwischendienst**. Gemeint sind Switches mit der verbreiteten Realtek-Weboberfläche, wie sie viele günstige Marken verwenden (z. B. HORACO, keepLink, Lianguo, Mokerlink), sowie alle Switches mit der Ersatz-Firmware [RTLPlayground](#rtlplayground). Ob ein Switch passt, entscheidet seine Weboberfläche, nicht die Marke — siehe [Unterstützte Geräte](#unterstützte-geräte).

Die Integration meldet sich an der Weboberfläche des Switches an und liest Geräte-Info, Port-Status und Zähler direkt von dessen Seiten aus. Sie erkennt dabei zwei Seitenaufbauten der Firmware: einen, bei dem die Port-Daten auf der Info-Seite stehen, und einen, bei dem sie auf der Port-Seite stehen (z. B. keepLink KP-9000-9XHML-X und HORACO ZX-SWTGW215AS). Pro Switch entsteht ein Gerät; mehrere Switches lassen sich parallel einbinden. Die Namen der Entitäten erscheinen in der Sprache von Home Assistant (Deutsch oder Englisch).

Läuft auf dem Switch die quelloffene Firmware [RTLPlayground](https://github.com/logicog/RTLPlayground), erkennt die Integration das automatisch und liest stattdessen deren JSON-Schnittstelle — siehe [RTLPlayground](#rtlplayground).

---

## Unterstützte Geräte

### Mit der Original-Firmware

| Modell | Ports | SFP+ | Status |
|--------|-------|------|--------|
| keepLink KP-9000-9XHML-X (HW V3.1, FW V100.9.9.1.7) | 8 × 2.5GbE | 1 × 10G | ✅ Getestet |
| HORACO ZX-SWTGW218AS (HW V1.1, FW V1.9.1) | 8 × 2.5GbE | 1 × 10G | ✅ Getestet |
| HORACO ZX-SWTGW215AS (HW V1.1, FW V1.9) | 5 × 2.5GbE | 1 × 10G | ✅ Getestet |
| keepLink KP9000-9XH-X | 8 × GbE | 1 × 10G | ☑️ Laut Originalprojekt bestätigt |
| HORACO HC-SWTGW218AS | 8 × GbE | 2 × 10G | ☑️ Laut Originalprojekt bestätigt |
| HORACO HC-SWTGW215AS | 5 × GbE | — | ☑️ Laut Originalprojekt bestätigt |

Andere Switches mit Realtek RTL8372/RTL8373 und derselben Weboberfläche (Anmeldung mit Benutzername und Passwort auf Port 80, Seiten `info.cgi` und `port.cgi`) funktionieren sehr wahrscheinlich auch.

### Mit der Ersatz-Firmware [RTLPlayground](#rtlplayground)

| Modell | Ports | SFP+ | Status |
|--------|-------|------|--------|
| keepLink KP-9000-9XHML-X (HW V3.1) | 8 × 2.5GbE | 1 × 10G | ✅ Getestet |
| keepLink KP-9000-9XHML-X (HW V3.2) | 8 × 2.5GbE | 1 × 10G | ✅ Getestet |
| HORACO ZX-SWTGW218AS (HW V1.1) | 8 × 2.5GbE | 1 × 10G | ✅ Getestet |
| HORACO ZX-SWTGW215AS (HW V1.1) | 5 × 2.5GbE | 1 × 10G | ✅ Getestet |

Getestet mit RTLPlayground `v0.1.0-20261120-6c634ac-p4` aus [brunoz78/RTLPlayground](https://github.com/brunoz78/RTLPlayground/releases), das die Images für diese vier Modelle jede Woche baut. Die Weboberfläche ist auf allen Geräten gleich; jeder Switch aus der [Geräteliste von RTLPlayground](https://github.com/logicog/RTLPlayground/blob/main/doc/supported_devices.md) sollte deshalb funktionieren.

**Legende:** ✅ selbst getestet · ☑️ von anderen bestätigt oder sehr ähnlich

**Kompatibles Gerät gefunden?** Eröffne ein [Issue](https://github.com/brunoz78/generic_realtek_switch_ha/issues/new), damit es in die Tabelle aufgenommen wird.

---

## Funktionen

- 🔌 **Port-Überwachung** — ein Sensor pro Port mit Verbindung und Geschwindigkeit (z. B. `Getrennt`, `1000M`, `2500M`), optional Duplex, Flusskontrolle, Paket- und Fehlerzähler
- 🟩 **Port-Leiste fürs Dashboard** — eigene Karte zeigt alle Ports eines Switches wie in der Weboberfläche von RTLPlayground, Farbe nach Geschwindigkeit
- 🔄 **Neustart-Taste** — Switch per Knopfdruck aus jedem Dashboard oder jeder Automation neu starten
- 🔀 **Ports ein- und ausschalten** — bei RTLPlayground ein Schalter pro Port, z. B. für Automationen
- ⬆️ **Firmware-Update** — bei RTLPlayground neue Firmware direkt aus Home Assistant aufspielen, das passende Image wird automatisch gewählt
- ⚡ **Direkte Abfrage im LAN** — vollständig lokal, keine Cloud, kein Proxy
- 🔧 **Einstellbares Abfrageintervall** — 10 bis 300 Sekunden (Standard 30 s)

---

## Installation

### Über HACS (empfohlen)

1. HACS öffnen und nach **Generic Realtek Switch** suchen
2. Herunterladen und Home Assistant neu starten
3. **Einstellungen → Geräte & Dienste → Integration hinzufügen → Generic Realtek Switch**

Die Integration ist in der Standardliste von HACS, ein benutzerdefiniertes Repository ist nicht nötig.

### Manuell

1. Die Datei `generic_realtek_switch.zip` des neuesten [Releases](https://github.com/brunoz78/generic_realtek_switch_ha/releases/latest) herunterladen
2. Entpacken und den Ordner `generic_realtek_switch/` nach `<config>/custom_components/` kopieren
3. Home Assistant neu starten und die Integration über die Oberfläche hinzufügen

---

## Einrichtung

| Feld | Standard | Hinweis |
|------|----------|---------|
| IP-Adresse des Switches | — | z. B. `192.168.1.100` |
| HTTP-Port | `80` | Nur ändern, wenn die Weboberfläche auf einem anderen Port läuft |
| Benutzername | `admin` | Werkseinstellung der meisten Modelle; bei [RTLPlayground](#rtlplayground) einfach `admin` stehen lassen |
| Passwort | `admin` | Werkseinstellung der meisten Modelle; bei RTLPlayground ab Werk `1234` |

Für jeden Switch die Integration einmal hinzufügen. Nach der Einrichtung kannst du über **Konfigurieren** auf der Integrationskarte das Abfrageintervall anpassen (10–300 s).

**IP-Adresse oder Passwort später ändern:** Im Menü (⋮) des Switch-Eintrags **Neu konfigurieren** wählen. Entitäten, Verlauf und Dashboards bleiben erhalten. Lehnt ein Switch mit RTLPlayground das gespeicherte Passwort ab, fragt Home Assistant von sich aus nach dem neuen (Meldung unter *Einstellungen → Geräte & Dienste*).

---

## Entitäten

Pro Switch gibt es **ein Gerät** mit dem Namen `Switch <IP-Adresse>`, z. B. `Switch 192.168.1.100`. Alle Entitäten — auch die der einzelnen Ports — hängen direkt an diesem Gerät.

### Switch

| Entität | Typ | Beschreibung |
|---------|-----|--------------|
| Firmware | Sensor | Firmware-Version |
| MAC-Adresse | Sensor | MAC-Adresse des Switches |
| Aktive Ports | Sensor | Anzahl verbundener Ports |
| Ports gesamt | Sensor | Anzahl physischer Ports |
| Neustart | Taste | Startet den Switch neu |
| Betriebszeit | Sensor | z. B. `3d 14h 22m` — **nur** wenn die Firmware die Laufzeit meldet (KP-9000-9XHML-X und ZX-SWTGW215AS tun das nicht) |
| Temperatur | Sensor | Chip-Temperatur in °C — **nur** mit RTLPlayground |

### Pro Port *(N = 1 … Anzahl Ports)*

| Entität | Typ | Standard | Beschreibung |
|---------|-----|----------|--------------|
| Port N | Sensor | aktiv | Verbindung und Geschwindigkeit in einem: `Getrennt` · `Deaktiviert` · `10M` · `100M` · `1000M` · `2500M` · `5000M` · `10G`. Enthält alle Port-Werte als Attribute. |
| Port N Duplex | Sensor | deaktiviert | `Vollduplex` oder `Halbduplex` |
| Port N Flusskontrolle | Sensor | deaktiviert | `Ein` oder `Aus` |
| Port N Gesendete Pakete | Sensor | deaktiviert | Gesendete Pakete (fortlaufend) |
| Port N Empfangene Pakete | Sensor | deaktiviert | Empfangene Pakete (fortlaufend) |
| Port N Sendefehler | Sensor | deaktiviert | Fehlerhaft gesendete Pakete (fortlaufend) — steigende Werte deuten auf Kabel- oder Steckerprobleme hin |
| Port N Empfangsfehler | Sensor | deaktiviert | Fehlerhaft empfangene Pakete (fortlaufend) |
| Port N Gesendet / Empfangen | Sensor | deaktiviert | Bytes (fortlaufend) — **nur** wenn der Switch Byte-Zähler liefert (KP-9000-9XHML-X und ZX-SWTGW215AS tun das nicht) |
| Port N Gelernte Geräte | Sensor | deaktiviert | Anzahl MAC-Adressen, die der Switch an diesem Port gelernt hat, also etwa die Zahl der Geräte dahinter — **nur** mit RTLPlayground ab Oktober 2026 |
| Port N aktiv | Schalter | aktiv | Schaltet den Port ein oder aus (bis zum nächsten Neustart des Switches) — **nur** mit RTLPlayground, nicht für SFP-Steckplätze |

**Getrennt** heisst: Der Port ist eingeschaltet, aber es ist kein Gerät verbunden (kein Kabel oder Gegenstelle aus). **Deaktiviert** heisst: Der Port wurde in der Weboberfläche des Switches bewusst abgeschaltet.

Deaktivierte Entitäten lassen sich bei Bedarf unter **Einstellungen → Geräte & Dienste → Entitäten** einschalten.

Schlägt das Lesen der Statistikseite einmal fehl, zeigen die Paket- und Fehlerzähler kurz „Unbekannt“ statt `0`. So hält Home Assistant einen Aussetzer nicht fälschlich für einen Zählerreset, der die Langzeitstatistik verfälschen würde.

Die Entitäts-IDs sind unabhängig von der Sprache immer englisch und folgen dem Muster `sensor.switch_192_168_1_100_port_3`, `sensor.switch_192_168_1_100_port_3_duplex`, `…_flow_control`, `…_tx_packets`, `…_rx_errors`, `…_learned_macs` usw. In Automationen lauten die Zustände des Port-Sensors `disconnected`, `disabled`, `10m`, `100m`, `1000m`, `2500m`, `5000m` und `10g`.

---

## Dashboard-Karte „Port-Leiste“

![Port-Leiste im hellen und dunklen Design](docs/port-card.de.png)

Die Integration bringt eine eigene Karte mit, die alle Ports eines Switches als Leiste zeigt: Farbe nach Geschwindigkeit (gelb 10/100M, grün 1G, türkis 2.5G/5G, blau 10G), `getrennt` grau, abgeschaltete Ports gestrichelt. Ein Klick auf einen Port öffnet seine Details; beim Darüberfahren erscheinen Portname, SFP-Modul und gelernte Geräte. Sie funktioniert mit beiden Firmwares; Portname, SFP-Modul und gelernte Geräte meldet nur RTLPlayground.

Die Karte wird automatisch geladen, unter *Ressourcen* ist nichts einzutragen. Im Dashboard **Karte hinzufügen → Generic Realtek Switch** wählen und den Switch auswählen. Oder in YAML:

```yaml
type: custom:generic-realtek-switch-card
device: <Geräte-ID>   # im Karten-Editor auswählen
title: Keller         # optional, sonst der Gerätename
expected:             # optional: Ports, die mindestens so schnell laufen sollen
  2: 2.5G
  8: 2.5G
```

**Soll-Geschwindigkeit:** Für Ports unter `expected` (im Karten-Editor: „Soll-Geschwindigkeit pro Port“, z. B. `2:2.5G, 8:2.5G`) warnt die Karte, sobald der Port langsamer läuft oder getrennt ist: roter Rahmen mit `!`-Abzeichen, „⚠ 1 unter Soll“ in der Kopfzeile und „Soll 2.5G, ist 1G“ im Tooltip. Bewusst abgeschaltete Ports warnen nicht.

**Aktionen in der Kopfzeile:** ↻ startet den Switch neu (nach Rückfrage), **Update** erscheint, wenn die Firmware-Entität eine neue Version anbietet, und öffnet sie, ↗ öffnet die Weboberfläche des Switches. Jede Aktion lässt sich im Karten-Editor ausschalten (`show_reboot`, `show_update`, `show_web`: `false`).

**Ports ein- und ausschalten:** Mit der Option **Ports per langem Drücken ein-/ausschalten** (`port_toggle: true`, standardmässig aus) schaltet ein **langes Drücken** (1 Sekunde, die Kachel füllt sich dabei) einen Port aus oder ein — erst **nach einer Rückfrage**. Ein kurzer Klick öffnet weiterhin die Details. Dafür nutzt die Karte den Schalter „Port N aktiv“ des Ports; ist er in Home Assistant deaktiviert, sagt die Karte, wo man ihn aktiviert. Nur mit RTLPlayground, nicht für SFP-Steckplätze. Passiert in der Home-Assistant-App beim langen Drücken nichts, zeigt sie noch eine ältere Karte aus ihrem Zwischenspeicher – siehe nächster Absatz.

Nach einem Update der Integration lädt der Browser die neue Karte von selbst; falls nicht, die Seite einmal mit Strg+F5 neu laden. **Die Home-Assistant-App (Android/iOS) hat einen eigenen Zwischenspeicher** und lädt die Karte nach einem Update oft nicht neu: dort *Einstellungen → Companion App → Fehlerbehebung → Frontend-Cache zurücksetzen* wählen und die App neu starten.

---

## Beispiel-Automationen

### Benachrichtigung, wenn ein Port ausfällt

```yaml
alias: "Switch-Port 3 getrennt"
triggers:
  - trigger: state
    entity_id: sensor.switch_192_168_1_100_port_3
    to: "disconnected"
    for: "00:00:30"
actions:
  - action: notify.mobile_app
    data:
      title: "⚠️ Netzwerk-Warnung"
      message: "Switch-Port 3 ist nicht mehr verbunden"
```

### Wöchentlicher Neustart

```yaml
alias: "Switch-Neustart Sonntag 3 Uhr"
triggers:
  - trigger: time
    at: "03:00:00"
conditions:
  - condition: time
    weekday: [sun]
actions:
  - action: button.press
    target:
      entity_id: button.switch_192_168_1_100_reboot
```

---

## Funktionsweise

Bei jeder Abfrage (alle N Sekunden):

1. **Anmeldung** — `POST /login.cgi` mit Benutzername, Passwort und `MD5(Benutzername + Passwort)`; der Hash wird bei den folgenden Anfragen als Cookie mitgeschickt
2. `GET /info.cgi` → Modell, Firmware, MAC, Laufzeit; je nach Firmware zusätzlich Link und Geschwindigkeit pro Port
3. `GET /port.cgi?page=stats` → Paket- und Fehlerzähler pro Port
4. `GET /port.cgi` → Port aktiviert/deaktiviert; steht auf `/info.cgi` keine Porttabelle (z. B. KP-9000-9XHML-X, ZX-SWTGW215AS), kommen Link, Geschwindigkeit/Duplex und Flusskontrolle von hier

Die **Neustart**-Taste sendet `POST /reboot.cgi` mit `cmd=reboot`.

Jede Anfrage schickt den HTTP-Header `Referer` mit. Neuere Firmware (z. B. V100.9.9.1.7 auf Hardware V3.1) liefert ohne diesen Header eine leere Seite — deshalb bleibt eine direkt in die Adresszeile eingegebene URL wie `http://<ip>/info.cgi` dort weiss. Ältere Firmware (z. B. V1.9 auf Hardware V1.1) prüft das nicht.

Zwischen den einzelnen Anfragen liegt eine Pause von 0,4 s, damit der Mikrocontroller des Switches nicht überlastet wird. Bricht der Switch eine Verbindung ohne Antwort ab (kommt bei manchen Firmware-Versionen gelegentlich vor), wird die Anfrage bis zu dreimal wiederholt.

---

## RTLPlayground

[RTLPlayground](https://github.com/logicog/RTLPlayground) ist eine quelloffene Ersatz-Firmware für Switches mit Realtek RTL8372/RTL8373. Die Integration erkennt sie beim Einrichten und bei jedem Start von Home Assistant an der Anmeldeseite. Wird ein bereits eingebundener Switch umgeflasht, stellt sie selbst um, sobald der Eintrag neu geladen wird (Einstellungen → Geräte & Dienste → Generic Realtek Switch → ⋮ → **Neu laden**) oder Home Assistant neu startet — vorausgesetzt, IP-Adresse und Passwort sind gleich geblieben; sonst **Neu konfigurieren** verwenden. Duplex- und Flusskontroll-Entitäten der Original-Firmware verschwinden dabei.

**Einrichtung:** wie oben. RTLPlayground kennt keinen Benutzernamen: Das Feld kann auf `admin` stehen bleiben, es wird ignoriert. Das Passwort ist ab Werk `1234`.

**Was anders ist:**

| | Original-Firmware | RTLPlayground |
|---|---|---|
| Port N, Gesendete/Empfangene Pakete, Sende-/Empfangsfehler | ✅ | ✅ |
| Port N Duplex, Port N Flusskontrolle | ✅ | — (meldet die Firmware nicht) |
| Temperatur des Switch-Chips | — | ✅ |
| Letzter Neustart (Zeitpunkt, aus der Betriebszeit) | — | ✅ ab Firmware mit Betriebszeit (`uptime` in `/information.json`) |
| Port-Name und SFP-Modul | — | als Attribute `port_name` und `sfp_module` am Sensor „Port N“ |
| Gelernte Geräte pro Port | — | ✅ ab Oktober 2026 (`macs` in den Portdaten) |
| Port ein-/ausschalten | — | ✅ Schalter „Port N aktiv“ |
| Firmware | z. B. `V1.9.1` | z. B. `RTLPlayground v0.1.0-20261120-6c634ac-p4` (Version, Build-Datum, Commit) |

Ein SFP-Steckplatz ohne Modul erscheint als `Getrennt`, nicht als `Deaktiviert`.

**Ports ein- und ausschalten:** Für jeden RJ45-Port gibt es den Schalter **Port N aktiv** (`switch.switch_<ip>_port_<n>_enabled`). Er wirkt wie das Deaktivieren in der Weboberfläche und ändert nur die laufende Konfiguration: Nach einem Neustart des Switches ist der Port wieder so, wie er im Flash gespeichert ist; dauerhaft wird es erst mit „Im Flash speichern“ in der Weboberfläche. **Vorsicht:** Wer den Port ausschaltet, über den Home Assistant oder der eigene Rechner den Switch erreicht, sperrt sich bis zum nächsten Neustart aus. Die Karte schaltet deshalb nur nach langem Drücken und einer Rückfrage; Schalter, die du nie brauchst, kannst du in Home Assistant deaktivieren. SFP-Steckplätze haben keinen Schalter.

**Anmeldungen:** Die bisherige Firmware kennt nur eine angemeldete Sitzung. Meldet man sich im Browser an, verliert Home Assistant seine Sitzung. Die Integration erkennt das und **pausiert die Abfrage dann für 5 Minuten** (die Entitäten sind so lange „Nicht verfügbar“), damit die Weboberfläche benutzbar bleibt; danach meldet sie sich wieder an — und meldet damit den Browser ab. Kennt die Firmware mehrere Sitzungen zugleich, merkt die Integration das bei der Anmeldung: Browser und Home Assistant stören sich dann nicht, und nach einem Neustart des Switches meldet sie sich sofort wieder an, ohne Pause.

**Firmware-Update:** Für Switches mit RTLPlayground gibt es die Entität **Firmware** (`update.switch_<ip>_firmware`). Sie vergleicht die installierte Version mit dem neuesten Release eines GitHub-Repositorys (Standard `brunoz78/RTLPlayground`, änderbar unter **Konfigurieren**) und zeigt wie andere Geräte in Home Assistant „Update verfügbar“ an, samt Release-Notizen – aber nur, wenn das Release ein Image für genau dieses Modell enthält. Das Standard-Repository baut nur die oben getesteten Modelle; für andere Switches bleibt die Entität ruhig, bis du unter **Konfigurieren** ein Repository mit passenden Images einträgst. **Installieren** lädt das Image für genau dieses Gerät herunter – erkannt am Namen der Platine (PCB), den die Firmware meldet und der in jedem Image steht; bei Firmware, die ihn noch nicht meldet, am Gerätenamen –, prüft Grösse und Prüfsumme, lädt es wie die Weboberfläche auf den Switch und wartet, bis er wieder läuft (etwa 1–2 Minuten). Passt kein Image des Releases zum Gerät, wird nichts aufgespielt. Ein Switch mit weniger als 1 MB Flash zeigt eine neue Version zwar an, aber ohne **Installieren**: Seine Firmware nimmt Updates über das Netzwerk nicht an, er lässt sich nur per Klemme aufspielen. Werden mehrere Switches gleichzeitig aktualisiert, arbeitet die Integration sie nacheinander ab, damit kein Upload abbricht, weil ein vorgeschalteter Switch gerade neu startet. Ein abgebrochener Upload ist ohnehin harmlos: Die Firmware übernimmt ein Image erst, wenn es vollständig ist und die Prüfsumme stimmt. Das Repository fragt die Integration höchstens einmal pro Stunde ab; ob ein neues Release ein passendes Image hat, prüft sie einmal pro Release und Modell (Download der Images, je 512 KiB).

**Abfrage:** `POST /login` mit dem Passwort → Sitzungs-Cookie; danach `GET /information.json` (Modell, MAC, Firmware, Temperatur) und `GET /ports.json` sowie `GET /traffic.json` (Port-Einstellungen, Link und Geschwindigkeit, Paket- und Fehlerzähler pro Port). Firmware von vor November 2026 hat stattdessen ein einziges `GET /status.json`; das erkennt die Integration selbst. Die Neustart-Taste ruft `GET /reset` auf, ein Firmware-Update `POST /upload`, ein Port-Schalter `POST /cmd` mit `port <n> up` bzw. `down`, bei älterer Firmware `on` bzw. `off`.

---

## Mitwirken

Ablauf: Fork → Branch → Pull Request → alle CI-Prüfungen grün (HACS, hassfest, Parser-Tests) → Merge.

Die Tests laufen ohne Switch und ohne Home Assistant gegen echte Seiten der getesteten Modelle (`tests/fixtures/`):

```bash
pip install -r requirements_test.txt
python -m pytest tests
```

Wer ein neues Modell ergänzt, legt am besten dessen `info.cgi`, `port.cgi` und `port.cgi?page=stats` (MAC und IP anonymisiert) als neuen Ordner unter `tests/fixtures/` ab.

**Kompatibles Gerät gefunden?** Eröffne ein [Issue](https://github.com/brunoz78/generic_realtek_switch_ha/issues/new) mit Modell, Firmware-Version und Port-Ausstattung, dann wird es in die Tabelle aufgenommen.

---

## Lizenz

MIT — siehe [LICENSE](LICENSE)

## Danksagung

Ursprünglich ein Fork von [gtrancillo/horaco_switch_ha](https://github.com/gtrancillo/horaco_switch_ha).

Wissen über die CGI-Endpunkte und den Abfrage-Ansatz stammt aus [byte4geek/switch-dashboard](https://github.com/byte4geek/switch-dashboard).
