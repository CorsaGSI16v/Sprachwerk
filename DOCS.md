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

## Timer
Schalte in den Einstellungen „Timer, Wecker und Erinnerungen“ ein und speichere. Nabu versteht dann „Stelle einen Timer auf zehn Minuten“, „Zehn Minuten Timer“, „Wie lange läuft der Timer noch“ und „Timer aus“. Ist die Zeit um, meldet er sich an dem Satelliten, an dem der Timer gestellt wurde, bis zu fünfmal. „Timer aus“ beendet eine laufende Meldung. Klingelt nichts, löscht es alle Timer. Die Meldung kann einige Sekunden später kommen.

## Ereignisse
„Befehl hinzufügen“ → „Bei einem Ereignis“ startet einen Ablauf ohne gesprochenen Satz. Auslöser sind:

- **Gerät oder Sensor:** zum Beispiel wenn es klingelt, ein Fenster seit zehn Minuten offen ist oder ein Messwert über eine Grenze steigt
- **Uhrzeit:** täglich oder an bestimmten Wochentagen
- **Sonnenaufgang oder Sonnenuntergang:** auch einige Minuten davor oder danach

Die Schritte funktionieren wie bei einem Sprachbefehl. In Ansagen und Nachrichten kannst du `{{ geraet }}` und `{{ wert }}` verwenden. Zusätzlich gibt es ein Zeitfenster und eine Pause, damit ein Ereignis nicht zu oft auslöst. „Simulieren“ zeigt den Ablauf und kann ihn zum Testen starten.

War ein Gerät nur kurz nicht verfügbar, löst seine Rückkehr nichts aus. Ereignisse stehen in der eigenen Automation „Sprachbefehle Ereignisse“. Für Alarme, auf die du dich verlassen musst, reicht eine Ansage allein nicht aus.

## Antwort vom Skript
Mit dem Häkchen „Antwort vom Skript“ übergibt ein Befehl den Rest des Satzes an ein Skript in Home Assistant. Das Skript gibt mit `stop` und `response_variable` ein Feld `text` zurück, und Nabu liest es vor. „Diese Wörter am Anfang weglassen“ entfernt den festen Teil, aus „Notiz Milch kaufen“ wird dann „Milch kaufen“. Zahlen rund um „Uhr“ werden zu Ziffern.

Ein Satz wie `Notiz {text}` nimmt beliebigen Text an. Das funktioniert beim Tippen sowie mit Whisper oder einer Cloud-Erkennung. Speech-to-Phrase kennt nur feste Sätze, dort musst du die Möglichkeiten auflisten, zum Beispiel `Notiz (Milch|Brot|Eier) kaufen`.

## Zahlen als Ziffern
Freie Spracherkennungen wie Whisper schreiben „Radio auf 30 %“ statt „Radio auf dreißig Prozent“. Mit „Zahlen auch als Ziffern verstehen“ in den Einstellungen gilt beides, ohne dass du Sätze ändern musst. Schreibe Zahlen in Sätzen weiterhin als Wort. Für Speech-to-Phrase ist das nicht nötig und verlängert nur das Lernen.

## Ähnliche Sätze

Freie Spracherkennungen verhören sich leicht, zum Beispiel „Wie spät ist das“ statt „Wie spät ist es“. Mit „Ähnliche Sätze erkennen“ in den Einstellungen findet Nabu trotzdem den richtigen Befehl:

1. Schalter einschalten und speichern.
2. Home Assistant einmal neu starten. Etwa eine halbe Minute später richtet sich „Sprachwerk“ unter Einstellungen > Geräte & Dienste selbst ein. Fehlt der Eintrag, füge ihn dort über „Integration hinzufügen“ hinzu.
3. Unter Einstellungen > Sprachassistenten deinen Assistenten öffnen und als Unterhaltungsagent „Sprachwerk“ wählen.

Genaue Sätze und die eingebauten Befehle von Home Assistant kommen immer zuerst. Erst wenn beides nicht passt, wird gesucht. Unterscheiden sich zwei Befehle kaum, passiert lieber nichts. Zahlen, Tage und Wörter wie an, aus, lauter oder nicht müssen genau stimmen. Sätze mit freiem Text wie „Termin {text}“ sind nicht dabei.

Sprachwerk legt dafür `custom_components/sprachwerk` und `sprachwerk_saetze.json` im Konfigurationsordner an. Zum Entfernen schaltest du den Schalter aus, wählst im Sprachassistenten wieder „Home Assistant“, löschst den Eintrag unter Geräte & Dienste und danach den Ordner.

## Überschneidungen
Unter „Befehle prüfen“ öffnet „Überschneidungen anzeigen“ einen Vergleich aller aktiven Befehle:

- **Wort oder Satz prüfen:** zeigt, welcher Befehl startet und welche Befehle das Wort enthalten.
- **Gleiche Sätze:** Der Satz gehört zu mehreren Befehlen. In der Regel starten dann alle.
- **Leicht zu verwechseln:** Die Sätze unterscheiden sich nur in einem ähnlich klingenden oder kurzen Wort.
- **Stichwörter:** welches Stichwort welchen Befehl startet und welche Befehle vorgehen.

Verglichen werden die Befehle in Sprachwerk, nicht die mitgelieferten Sätze von Home Assistant.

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
