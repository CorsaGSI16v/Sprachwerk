# Sprachwerk

Baue deine Sprachbefehle für Home Assistant grafisch: Satz eintippen oder einsprechen, Gerät auswählen, speichern, fertig.

![Sprachwerk: Befehlsliste, Sätze, Stichwörter und Ablauf](bild.png)

## Das kann Sprachwerk

- **Befehle als Ablauf:** mehrere Schritte nacheinander oder gleichzeitig, mit Wartezeiten und eigenen Antworten
- **Freier sprechen:** Synonyme, Füllwörter wie „bitte“ und „jetzt“ sowie Stichwörter, die einen Befehl auslösen
- **Fertige Vorlagen:** alle Befehle für ein Gerät auf einmal, Saugroboter, Musik, Energie, Termine und Müll, Durchsagen, Szenen, Tagesbericht, Wecker und Erinnerungen
- **Prüfen ohne Risiko:** Sätze ausprobieren und den Ablauf simulieren, bevor ein Gerät schaltet
- **Absicherung:** Rückfrage, Zeitfenster, Rückgängig und automatische Sicherungen
- **Protokoll:** zeigt nicht verstandene Sätze und macht daraus auf Wunsch einen Befehl

## Voraussetzungen

- ein eingerichteter Sprachassistent in Home Assistant, zum Beispiel mit Speech-to-Phrase und Piper
- in der `configuration.yaml`:

```yaml
homeassistant:
  packages: !include_dir_named packages
```

## Datenschutz

Befehle, Gerätenamen und Protokolle bleiben in deinem Home Assistant. Sprachwerk selbst sendet nichts ins Internet. Nur wenn du im Editor das Mikrofon benutzt, wertet dein Browser die Sprache aus, je nach Browser über dessen Hersteller.

## Installation

1. In Home Assistant: Einstellungen > Apps > App-Store > drei Punkte > Repositories, Adresse dieses Repositorys einfügen.
2. „Sprachwerk“ installieren, starten und in der Seitenleiste anzeigen.
