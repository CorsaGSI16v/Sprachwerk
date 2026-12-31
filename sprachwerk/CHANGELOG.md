## 2.11.0
- Neu in den Einstellungen: „Ähnliche Sätze erkennen“. Passt kein Satz genau, nimmt der Unterhaltungsagent „Sprachwerk“ den ähnlichsten. Bei Zahlen und Wörtern wie an, aus, heute oder lauter rät er nie. Braucht einmalig einen Neustart von Home Assistant

## 2.10.0
- Neu in den Einstellungen: „Zahlen auch als Ziffern verstehen“. Alle Sätze, Timer und Wecker nehmen dann auch „30“, „30 %“, „80er“ und „16:30 Uhr“ an. Gedacht für freie Spracherkennungen wie Whisper

## 2.9.1
- Neu bei jedem Befehl: „Antwort vom Skript“. Ein Skript in Home Assistant bekommt den Rest des Satzes und liefert den Text, den Nabu vorliest
- Sätze mit sehr vielen Kombinationen zeigen seltener unnötige Hinweise

## 2.9.0
- Neu: Ereignisse. Abläufe starten jetzt auch ohne Satz, wenn ein Gerät oder Sensor etwas meldet, zu einer Uhrzeit oder bei Sonnenauf- und -untergang. Zu finden unter „Befehl hinzufügen“ → „Bei einem Ereignis“
- Beim Speichern werden Template-Sensoren und Nachrichten nur noch neu geladen, wenn sich dort etwas geändert hat. Andere Automationen lösen dadurch seltener versehentlich aus

## 2.8.2
- Neu: Timer. „Stelle einen Timer auf zehn Minuten“, „Wie lange läuft der Timer noch“, „Timer aus“. Gehört zu „Timer, Wecker und Erinnerungen“ in den Einstellungen, mehrere Timer gleichzeitig sind möglich
- Neu unter „Befehle prüfen“: „Überschneidungen anzeigen“. Du siehst, welche Sätze mehrere Befehle starten, welche leicht zu verwechseln sind und welche Stichwörter wohin führen. Wörter und Sätze kannst du dort direkt ausprobieren
- Energie: Der Überblick nennt jetzt auch den Ertrag von heute und hört zusätzlich auf „Solarbericht“ und „Status der Solaranlage“

## 2.8.1
- Nach einem Update lässt sich „Speichern“ anklicken, auch wenn du nichts geändert hast. Ein Hinweis erinnert daran, damit neue Knöpfe und Auswahlfelder in Home Assistant ankommen

## 2.8.0
- Neues Paket „Nachrichten“: Nabu liest Schlagzeilen aus RSS-Feeds vor. Vorschläge sind dabei, eigene Feeds kannst du eintragen

## 2.7.1
- Nach einer Neuinstallation ist das Startpaket „Plaudern“ dabei: 25 Fragen mit zufälligen Antworten, ganz ohne Geräte. Vorhandene Befehle bleiben unverändert
- „Plaudern“ gibt es auch unter „Befehlspakete“

## 2.7.0
- Top-Liste: Wähle, welche Arten von Befehlen vorkommen, zum Beispiel nur Musik und Licht
- Art und Top 5 oder Top 10 lassen sich direkt am Dashboard umschalten. Kopiere dafür die Karte einmal neu
- Befehle, die ein Wort aus dem gesprochenen Satz brauchen, erscheinen nicht mehr als Knopf

## 2.6.1
- Speech-to-Phrase wird nach dem Speichern zuverlässiger neu gestartet: Sprachwerk findet die App selbst und versucht einen zweiten Weg, wenn der erste scheitert
- Nach dem Neustart siehst du, wann die Sätze fertig gelernt sind
- Ist ein Neustart ausgefallen, wird er beim nächsten Speichern nachgeholt
- Neuer Knopf „Sätze neu lernen“ in den Einstellungen
- Paket „Termine und Müll“: „Welcher Müll ist diese Woche dran“
- Befehlspakete behalten Satzvarianten, die es noch nicht gibt, statt den ganzen Satz auszulassen
- Beschreibung nennt Speech-to-Phrase und Piper

## 2.6.0
- Befehlspakete: viele passende Befehle auf einmal, später jederzeit änderbar
- Saugroboter komplett: Steuern, Programme, Saugkraft, Wassermenge, Karten, Station, Fragen und Wartung, je nachdem, was dein Gerät kann
- Musik: „Nächstes Lied“, „Was läuft gerade“, „Ton aus“, gemeint ist immer das Gerät, das gerade spielt
- Energie: Solarleistung, Verbrauch, Speicher, Netz und „Lohnt sich jetzt die Waschmaschine“
- Termine und Müll: „Welche Tonne kommt morgen raus“, „Was steht heute an“
- Durchsagen: „Sag allen, das Essen ist fertig“ an Nachrichten-Dienste, Textfelder, MQTT, Skripte und Satelliten
- Kategorien: Befehle in der Liste zusammenfassen und ein- und ausklappen, auf Wunsch mit Vorschlägen
- Speichern meldet keinen Konflikt mehr, wenn genau dieser Stand schon gespeichert ist

## 2.5.0
- Stichwörter je Befehl: Kommen alle vor, startet der Befehl, egal was drumherum steht. Genauere Befehle gehen vor, „nicht“ und „kein“ verhindern den Start
- Füllwörter wie „bitte“ und „jetzt“ gelten in allen Sätzen, änderbar in den Einstellungen
- Räume saugen: „Sauge das Wohnzimmer“ reinigt nur diesen Raum
- Passt ein Satz nur fast, zeigt der Editor den ähnlichsten Befehl und die unbekannten Wörter
- Beschreibung mit Bild, Logo und Symbol im App-Store

## 2.4.2
- Kurze Namen bei Sätzen mit vielen Zahlen, vorhandene lange Namen werden beim Öffnen gekürzt
- Fragen beantworten, auch mit zufälliger Antwort aus einer Sammlung
- Simulation zeigt die Rückfrage nur noch, wenn sie eingeschaltet ist
- Wartezeit direkt beim Anlegen und Einfügen wählbar

## 2.4.1
- Neuer Name: Sprachwerk

## 2.4.0
- „Sag Bescheid, wenn die Waschmaschine fertig ist“
- Wecker und Erinnerungen, die auch einen Neustart überstehen
- Befehle als Vorlage teilen und übernehmen, ohne eigene Gerätenamen

## 2.3.0
- Anschlussbefehle: nach „Schalte das Licht ein“ genügt „heller“, „mach es aus“ oder „auf dreißig“
- Zeitfenster je Befehl, einzeln und insgesamt abschaltbar

## 2.2.0
- Bericht zusammenstellen: Wetter, Termine, offene Fenster und Messwerte in einer Antwort
- „Mach das rückgängig“ stellt den Zustand vor dem letzten Befehl wieder her
- Einstellungen an einer Stelle

## 2.1.0
- Szenen aufnehmen: Geräte einstellen, Zustand festhalten, fertig ist der Befehl
- Musik wird leiser, während der Satellit zuhört, nur in dessen Raum

## 2.0.0
- Protokoll: nicht verstandene Sätze ansehen, auf Wunsch anhören und daraus Befehle machen, dazu das Tempo jedes Schritts
- Rückfrage vor heiklen Befehlen
- Befehle ein- und ausschalten
- Zeitangaben wie „in dreißig Minuten“
- Nutzung zählen, Top 5 oder Top 10 als Knöpfe fürs Dashboard

## 1.5.0
- Synonyme, die in allen Befehlen gelten

## 1.4.0
- Alle passenden Befehle für ein Gerät auf einmal anlegen
- Befehlsliste filtern

## 1.3.0
- Standardbefehle zum Auswählen (Schalte, Öffne, Stelle, Wechsle, Zeige, Starte und weitere)
- Eingänge, Klangmodi und Auswahlfelder werden aus Home Assistant angeboten
- Kameras in der Geräteliste

## 1.2.0
- Keine Gerätenamen oder Befehle mehr im Code, alles kommt aus Home Assistant
- Vorlage für Lautstärke-Befehle mit Geräteauswahl

## 1.1.0
- Zahlen aus dem Satz (Lautstärke, Helligkeit, Temperatur, Position)

## 1.0.0
- Erste Version
