# Sprachwerk

Legt Sprachbefehle grafisch an und speichert sie in `/config/packages/sprachbefehle.yaml`.
Andere Konfigurationsdateien werden nicht verändert.

## Voraussetzung
In der `configuration.yaml`:

    homeassistant:
      packages: !include_dir_named packages

## Speichern
1. Der alte Stand wird gesichert (die letzten 30 bleiben erhalten).
2. Home Assistant prüft die Konfiguration. Bei einem Fehler kommt der alte Stand zurück.
3. Automationen und Skripte werden neu geladen.
4. Speech-to-Phrase wird neu gestartet, aber nur wenn sich Sätze geändert haben.

## Optionen
- `speech_to_phrase_neu_starten`: automatischen Neustart ein- oder ausschalten.
- `speech_to_phrase_slug`: nur nötig, wenn Speech-to-Phrase nicht automatisch gefunden wird.

- `protokoll`: Sprachanfragen mitschreiben. Bleibt im Addon, die letzten 500 Einträge.
- `aufnahmen_tage`: Aufnahmen in `/share/assist_pipeline` nach so vielen Tagen löschen, 0 = nie. Betrifft nur Dateien, die Home Assistant dort selbst angelegt hat.

## Aufnahmen
Nur wenn in der `configuration.yaml` eingeschaltet:

    assist_pipeline:
      debug_recording_dir: /share/assist_pipeline

Dann wird alles aufgenommen, was nach dem Aktivierungswort gesagt wird. Informiere Mitbewohner und Gäste.

## Einsprechen
Braucht Chrome oder Edge und Home Assistant per HTTPS. Die Erkennung läuft über den Dienst des Browsers.

Enthält js-yaml (MIT) und Material Design Icons (Apache 2.0).
