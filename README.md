# Sprachwerk

Sprachbefehle für Home Assistant: grafisch bauen, testen, sprechen.

- Sätze und Abläufe als Baum anlegen, prüfen und simulieren
- Geräte und Räume kommen direkt aus Home Assistant
- Synonyme, Zahlen, Zeitangaben, Rückfragen, Rückgängig, Wecker und Erinnerungen
- Protokoll für nicht verstandene Sätze

## Installation
1. In Home Assistant: Einstellungen > Apps > App-Store > drei Punkte > Repositories, Adresse dieses Repositorys einfügen.
2. „Sprachwerk“ installieren, starten und in der Seitenleiste anzeigen.
3. In der `configuration.yaml`:

       homeassistant:
         packages: !include_dir_named packages

Dieses Repository enthält keine Gerätenamen oder persönlichen Befehle. Beides liegt nur in der eigenen Home-Assistant-Installation.
