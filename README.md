# Sprachwerk

Baue deine Sprachbefehle für Home Assistant grafisch: Satz eintippen oder einsprechen, Gerät auswählen, speichern, fertig.

![Sprachwerk: Befehlsliste, Sätze, Stichwörter und Ablauf](bild.png)

## Das kann Sprachwerk

- **Befehle als Ablauf:** mehrere Schritte nacheinander oder gleichzeitig, mit Wartezeiten und eigenen Antworten
- **Freier sprechen:** Synonyme, Füllwörter wie „bitte“ und „jetzt“ sowie Stichwörter, die einen Befehl auslösen
- **Fertige Vorlagen:** alle Befehle für ein Gerät auf einmal, Saugroboter, Musik, Energie, Termine und Müll, Nachrichten, Durchsagen, Szenen, Tagesbericht, Wecker und Erinnerungen
- **Prüfen ohne Risiko:** Sätze ausprobieren und den Ablauf simulieren, bevor ein Gerät schaltet
- **Absicherung:** Rückfrage, Zeitfenster, Rückgängig und automatische Sicherungen
- **Gleich ausprobieren:** Zum Start ist das Paket „Plaudern“ dabei, es braucht keine Geräte
- **Protokoll:** zeigt nicht verstandene Sätze und macht daraus auf Wunsch einen Befehl

## Voraussetzungen

- ein eingerichteter Sprachassistent in Home Assistant. Empfohlen für einen schnellen Betrieb ohne Internet:
  - **[Speech-to-Phrase](https://github.com/OHF-Voice/speech-to-phrase)** erkennt, was du sagst. Es versteht nur Sätze, die es gelernt hat. Sprachwerk startet es nach dem Speichern neu, damit es deine Sätze lernt.
  - **[Piper](https://github.com/OHF-Voice/piper1-gpl)** spricht die Antworten
  - Beide installierst du in Home Assistant unter Einstellungen > Apps > App-Store und wählst sie dann in deinem Sprachassistenten aus
- in der `configuration.yaml`:

```yaml
homeassistant:
  packages: !include_dir_named packages
```

## Datenschutz

Befehle, Gerätenamen und Protokolle bleiben in deinem Home Assistant. Sprachwerk selbst sendet nichts ins Internet. Nutzt du das Paket „Nachrichten“, ruft Home Assistant die eingetragenen Feeds ab. Wenn du im Editor das Mikrofon benutzt, wertet dein Browser die Sprache aus, je nach Browser über dessen Hersteller.

## Installation

1. In Home Assistant: Einstellungen > Apps > App-Store > drei Punkte > Repositories, Adresse dieses Repositorys einfügen.
2. „Sprachwerk“ installieren, starten und in der Seitenleiste anzeigen.
