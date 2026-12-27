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
4. Speech-to-Phrase wird neu gestartet, wenn sich Sätze geändert haben oder der letzte Neustart ausgefallen ist. Sprachwerk zeigt dir, wann die Sätze gelernt sind. Von Hand geht es in den Einstellungen mit „Sätze neu lernen“.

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

## Füllwörter und Stichwörter
Füllwörter (Einstellungen) dürfen in jedem Satz am Anfang, nach dem ersten Wort und am Ende stehen.

Stichwörter trägst du beim Befehl ein, höchstens drei. Kommen alle vor, startet der Befehl. Ein genau passender Satz oder ein Befehl mit mehr Stichwörtern geht vor.

Speech-to-Phrase erkennt nur Sätze, die es gelernt hat. Freie Wörter um ein Stichwort herum versteht es deshalb nicht zuverlässig. Bei getippten Sätzen und bei Whisper funktionieren sie. Für Speech-to-Phrase helfen Füllwörter und eigene Sätze.

Wähle keine Stichwörter wie „Licht“: Damit würdest du auch die eingebauten Sätze von Home Assistant abfangen.

## Räume saugen
Ordne einmalig in den Einstellungen des Saugroboters (Zahnrad) die Segmente den Bereichen zu. Danach legst du über „Befehl hinzufügen“ und „Räume saugen“ die Befehle an.

## Befehlspakete
Unter „Befehl hinzufügen“ und „Befehlspakete“ legst du viele Befehle auf einmal an. Sätze, die es schon gibt, werden ausgelassen. Öffnest du ein Paket erneut, ersetzt es seine eigenen Befehle.

**Saugroboter komplett:** Sprachwerk zeigt nur, was dein Gerät in Home Assistant anbietet. Dort ausgeschaltete Entitäten fehlen. Die Stationsbefehle für Roborock (absaugen, Mopp waschen, trocknen) gehen direkt an das Gerät. Ob sie wirken, hängt vom Modell ab.

**Durchsage:** Bei MQTT gibst du Topic und Inhalt an, `{text}` wird durch die Nachricht ersetzt. Vorgeschlagen werden Topics aus deinen vorhandenen Automationen und Skripten.

## Kategorien
Trage beim Befehl eine Kategorie ein, zum Beispiel „Licht“. Befehle mit derselben Kategorie stehen dann in der Liste zusammen und lassen sich ausklappen. Mit „Kategorien“ unter der Liste bearbeitest du alle auf einmal und lässt dir Vorschläge machen. Ohne Kategorien bleibt die Liste, wie sie ist.

## Top-Liste am Dashboard
Unter „Nutzung und Dashboard“ wählst du Top 5 oder Top 10 und die Arten, die vorkommen sollen. Die Arten sind deine Kategorien. Kopiere die Karte ins Dashboard. Dort schaltest du mit `select.sprachbefehle_top_art` und `select.sprachbefehle_top_anzahl` um. Änderst du die Einstellung in Sprachwerk, gilt wieder diese.

## Startpaket
Nach der Installation enthält Sprachwerk nur das Paket „Plaudern“. Es gilt, sobald du speicherst. Brauchst du es nicht, lösche die Befehle.

## Nachrichten
Unter „Befehlspakete“ und „Nachrichten“ trägst du RSS-Feeds ein. Home Assistant ruft sie alle 15 Minuten ab, Nabu liest die Schlagzeilen vor. Beim ersten Mal musst du Home Assistant einmal neu starten. Dabei erfährt der Anbieter des Feeds wie beim Öffnen seiner Webseite deine Internetadresse.
