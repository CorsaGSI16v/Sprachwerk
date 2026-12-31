"""Sprachwerk: kleiner Dienst zwischen Editor und Home Assistant.

Schreibt nur /homeassistant/packages/sprachbefehle.yaml. Nur Standardbibliothek.
"""
import hashlib
import json
import os
import re
import shutil
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

try:
    from websockets.sync.client import connect
except ImportError:  # Protokoll entfällt, der Editor läuft trotzdem
    connect = None

API = os.environ.get("HA_API", "http://supervisor/core/api")
WS = os.environ.get("HA_WS", "ws://supervisor/core/websocket")
TOKEN = os.environ.get("SUPERVISOR_TOKEN", "")
CONFIG = Path(os.environ.get("CONFIG_DIR", "/homeassistant"))
DATA = Path(os.environ.get("DATA_DIR", "/data"))
WWW = Path(__file__).parent / "www"
# Ingress kommt immer von dieser Adresse, alles andere wird abgewiesen.
ALLOWED = set(os.environ.get("ALLOWED_IPS", "172.30.32.2").split(","))
FILE = CONFIG / "packages" / "sprachbefehle.yaml"
BACKUPS = DATA / "sicherungen"
LOGFILE = DATA / "protokoll.json"
AUDIO = DATA / "aufnahmen"
PENDING = DATA / "neu_lernen"
TRAIN = Path(os.environ.get("TRAIN_DIR", "/share/speech-to-phrase/train"))
RECORDINGS = Path(os.environ.get("RECORDINGS_DIR", "/share/assist_pipeline"))
KEEP = 30
LOCK = threading.Lock()
TYPES = {".html": "text/html", ".js": "text/javascript"}
DOMAINS = ["light", "switch", "cover", "climate", "media_player", "scene", "script", "vacuum", "select",
           "button", "fan", "remote", "input_boolean", "assist_satellite", "sensor", "binary_sensor",
           "weather", "number", "input_number", "camera", "calendar", "notify", "text", "input_text",
           "event", "person", "device_tracker", "lock", "alarm_control_panel", "timer", "input_select"]


class Problem(Exception):
    def __init__(self, text, code=400):
        super().__init__(text)
        self.code = code


def ha(method, path, body=None, timeout=60):
    data = json.dumps(body).encode() if body is not None else (b"{}" if method == "POST" else None)
    req = urllib.request.Request(API + path, data=data, method=method, headers={
        "Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode()
    except urllib.error.HTTPError as e:
        raise Problem(f"Home Assistant meldet Fehler {e.code}: {e.read().decode(errors='replace')[:300]}", 502)
    except OSError as e:
        raise Problem(f"Home Assistant ist nicht erreichbar ({e}).", 502)
    try:
        return json.loads(raw)
    except ValueError:
        return raw


def template(text):
    return ha("POST", "/template", {"template": text})


def read():
    return FILE.read_text("utf-8") if FILE.exists() else None


def rev(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16] if text is not None else "neu"


def options():
    try:
        return json.loads((DATA / "options.json").read_text())
    except (OSError, ValueError):
        return {}


def packages_on():
    """Hinweis, ob Paketdateien eingebunden sind. Liest nur, ändert nichts."""
    try:
        text = (CONFIG / "configuration.yaml").read_text("utf-8")
    except OSError:
        return False
    return bool(re.search(r"^\s+packages:\s*\S", text, re.M) or re.search(r"^homeassistant:\s*!include", text, re.M))


def write(text):
    FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = FILE.with_name(".sprachbefehle.tmp")
    tmp.write_text(text, "utf-8")
    os.replace(tmp, FILE)


def restore(old):
    if old is None:
        FILE.unlink(missing_ok=True)
    else:
        write(old)


def backup(text):
    BACKUPS.mkdir(parents=True, exist_ok=True)
    (BACKUPS / (time.strftime("%Y-%m-%d_%H-%M-%S") + ".yaml")).write_text(text, "utf-8")
    for f in sorted(BACKUPS.glob("*.yaml"))[:-KEEP]:
        f.unlink()


def check():
    return ha("POST", "/config/core/check_config", timeout=180)


def supervisor(endpoint, method="get", timeout=60):
    """Anfrage an den Supervisor über Home Assistant. Braucht keine zusätzlichen Rechte für das Addon."""
    return ws_ask({"type": "supervisor/api", "endpoint": endpoint, "method": method, "timeout": timeout})[0]


def find_stp():
    """Kennung der App Speech-to-Phrase. None, wenn sie sicher nicht installiert ist."""
    slug = str(options().get("speech_to_phrase_slug") or "").strip()
    if slug:
        return slug
    try:
        apps = (supervisor("/addons") or {}).get("addons")
    except Exception:  # noqa: BLE001 - dann gilt der übliche Name
        apps = None
    if not apps:
        return "core_speech-to-phrase"
    hit = [a["slug"] for a in apps if "speech-to-phrase" in re.sub(r"[ _]", "-", f"{a.get('slug')} {a.get('name')}".lower())]
    return next((h for h in hit if h.startswith("core_")), hit[0] if hit else None)


def restart_stp(manual=False):
    """Startet Speech-to-Phrase neu, damit es die Sätze lernt. Gibt (ok, Text, Startzeit) zurück."""
    PENDING.touch()
    if not manual and not options().get("speech_to_phrase_neu_starten", True):
        return False, "Automatischer Neustart ist ausgeschaltet. Starte Speech-to-Phrase selbst neu oder nutze „Sätze neu lernen“ in den Einstellungen.", 0
    slug = find_stp()
    if not slug:
        PENDING.unlink(missing_ok=True)
        return True, ("Die App Speech-to-Phrase ist nicht installiert. Läuft sie auf einem anderen Gerät, starte sie dort neu. "
                       "Mit einer anderen Spracherkennung wie Whisper ist kein Neustart nötig."), 0
    since, why = time.time(), []
    services = next((d["services"] for d in ha("GET", "/services") if d["domain"] == "hassio"), {})
    for name, field in (("app_restart", "app"), ("addon_restart", "addon")):
        if name in services:
            try:
                ha("POST", "/services/hassio/" + name, {field: slug}, 180)
                PENDING.unlink(missing_ok=True)
                return True, "Speech-to-Phrase neu gestartet", since
            except Problem as e:
                why.append(str(e))
            break
    try:
        if supervisor(f"/addons/{slug}/restart", "post", 180) is not None:
            PENDING.unlink(missing_ok=True)
            return True, "Speech-to-Phrase neu gestartet", since
    except Exception as e:  # noqa: BLE001
        why.append(str(e))
    return False, f"Speech-to-Phrase ({slug}) ließ sich nicht neu starten. Starte es unter Einstellungen > Apps selbst neu. " + " ".join(why)[:300], 0


def trained(since):
    """Schaut in den Trainingsordner von Speech-to-Phrase. Die Datei training_info.json entsteht erst, wenn das Lernen fertig ist."""
    try:
        dirs = [d for d in TRAIN.iterdir() if d.is_dir() and ((d / "training_info.json").exists() or (d / "sentences.yaml").exists())]
    except OSError:
        dirs = []
    age = lambda f: f.stat().st_mtime if f.exists() else 0  # noqa: E731
    done = [age(d / "training_info.json") for d in dirs]
    busy = any(age(d / "sentences.yaml") > since - 2 and not age(d / "training_info.json") for d in dirs)
    return {"known": bool(dirs), "done": bool(done) and max(done) > since and not busy, "last": int(max(done, default=0)), "pending": PENDING.exists()}


SENTENCES = CONFIG / "sprachwerk_saetze.json"
AGENT = CONFIG / "custom_components" / "sprachwerk"


def agent_files():
    """Den Gesprächsagenten nach Home Assistant kopieren. True, wenn sich etwas geändert hat."""
    src, changed = Path(__file__).parent / "agent", False
    for f in sorted(src.rglob("*")):
        if not f.is_file() or "__pycache__" in f.parts:
            continue
        to = AGENT / f.relative_to(src)
        new = f.read_bytes()
        if not to.exists() or to.read_bytes() != new:
            to.parent.mkdir(parents=True, exist_ok=True)
            to.write_bytes(new)
            changed = True
    return changed


def agent_there():
    return str(template("{{ integration_entities('sprachwerk') | list | count }}")).strip() not in ("0", "")


def agent_setup():
    """Eintrag anlegen. Geht erst, wenn Home Assistant nach dem Kopieren neu gestartet wurde."""
    if agent_there():
        return True
    try:
        r = ha("POST", "/config/config_entries/flow", {"handler": "sprachwerk", "show_advanced_options": False})
    except Exception:
        return False
    return bool(r) and r.get("type") in ("create_entry", "abort")


def agent_later():
    """Nach einem Neustart von Home Assistant die Einrichtung selbst abschließen."""
    while True:
        try:
            if SENTENCES.exists():
                agent_files()
                if agent_setup():
                    time.sleep(3600)
        except Exception as e:
            print("Ähnlichkeitssuche:", e)
        time.sleep(30)


def similar(data):
    """Satzliste ablegen und den Agenten einrichten, oder beides ruhen lassen."""
    if not data:
        if SENTENCES.exists():
            SENTENCES.unlink()
            return [[True, "Ähnlichkeitssuche ausgeschaltet"]]
        return []
    if not isinstance(data, dict) or not isinstance(data.get("s"), list):
        return [[False, "Die Ähnlichkeitssuche bekam keine Sätze."]]
    tmp = SENTENCES.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), "utf-8")
    tmp.replace(SENTENCES)
    changed = agent_files()
    if agent_setup():
        steps = [[True, f"Ähnlichkeitssuche mit {len(data['s'])} Sätzen aktualisiert"]]
        if changed:
            steps.append([False, "Die Ähnlichkeitssuche hat eine neue Fassung. Starte Home Assistant bei Gelegenheit neu."])
        return steps
    return [[False, "Für die Ähnlichkeitssuche starte Home Assistant einmal neu. Wähle danach unter Einstellungen > Sprachassistenten "
                    "bei deinem Assistenten als Unterhaltungsagent „Sprachwerk“."]]


def section(text, key):
    """Ein Abschnitt der Paketdatei als Text, zum Vergleichen."""
    m = re.search(rf"^{key}:.*\n(?:[ \-#].*\n|\n)*", (text or "") + "\n", re.M)
    return m.group(0).strip() if m else ""


def save(body):
    text = body.get("yaml")
    if not isinstance(text, str) or not text.strip():
        raise Problem("Es kam kein Inhalt an.")
    with LOCK:
        old = read()
        if body.get("rev") != rev(old) and text != old:
            raise Problem("Die Datei wurde inzwischen an anderer Stelle geändert. Exportiere deinen Stand, "
                          "lade die Seite neu und importiere ihn wieder.", 409)
        steps = []
        if old is not None:
            backup(old)
            steps.append([True, "Vorherigen Stand gesichert"])
        write(text)
        try:
            res = check()
        except Exception:
            restore(old)
            raise
        if res.get("result") != "valid":
            restore(old)
            before = check()
            if before.get("result") != "valid":
                raise Problem("Nicht gespeichert: Deine Home-Assistant-Konfiguration hat schon ohne diese Datei einen "
                              f"Fehler. Behebe ihn zuerst: {before.get('errors')}")
            raise Problem(f"Nicht gespeichert, der alte Stand ist wieder da. Home Assistant meldet: {res.get('errors')}")
        steps.append([True, "Konfiguration geprüft und gespeichert"])
        if res.get("warnings"):
            steps.append([False, "Warnung von Home Assistant: " + str(res["warnings"])[:600]])
        new = rev(text)

    # Ab hier ist gespeichert. Fehler werden gemeldet, aber nicht mehr zurückgerollt.
    try:
        steps += similar(body.get("saetze"))
    except (OSError, Problem) as e:
        steps.append([False, "Die Ähnlichkeitssuche ließ sich nicht einrichten. " + str(e)])
    try:
        ha("POST", "/services/script/reload")
        ha("POST", "/services/automation/reload")
        steps.append([True, "Automationen und Skripte neu geladen"])
        mark = 'unique_id: "sprachbefehle_editor_'
        want = mark in text
        # Neu laden macht alle Template-Sensoren kurz unverfügbar, deshalb nur bei echten Änderungen.
        if (want or mark in (old or "")) and section(text, "template") != section(old, "template"):
            if any(d["domain"] == "template" and "reload" in d["services"] for d in ha("GET", "/services")):
                ha("POST", "/services/template/reload")
                steps.append([True, "Zählung, Dashboard-Knöpfe und Erinnerungen aktualisiert"])
            elif want:
                steps.append([False, "Für Zählung, Dashboard-Knöpfe und Erinnerungen starte Home Assistant einmal neu. Danach nicht mehr nötig."])
        news = 'unique_id: "sprachbefehle_editor_nachricht_'
        if (news in text or news in (old or "")) and section(text, "rest") != section(old, "rest"):
            if any(d["domain"] == "rest" and "reload" in d["services"] for d in ha("GET", "/services")):
                ha("POST", "/services/rest/reload")
                steps.append([True, "Nachrichten neu abgerufen"])
            elif news in text:
                steps.append([False, "Für die Nachrichten starte Home Assistant einmal neu. Danach nicht mehr nötig."])
        hub = re.sub(r"[^\w-]", "", str(body.get("hub", "")))
        state = ""
        for _ in range(5):
            state = str(template("{{ states.automation | selectattr('attributes.id', 'defined') | "
                                 f"selectattr('attributes.id', 'eq', '{hub}') | map(attribute='state') | first | default('') }}}}")).strip()
            if state == "on":
                break
            time.sleep(1)
        if state == "off":
            steps.append([False, "Die Automation „Sprachbefehle Verteiler“ ist ausgeschaltet. Schalte sie in Home Assistant ein."])
        elif state != "on":
            steps.append([False, "Home Assistant kennt die Befehle noch nicht. " + (
                "Starte Home Assistant einmal neu." if packages_on() else
                "Trage in der configuration.yaml unter homeassistant: die Zeile „packages: !include_dir_named packages“ "
                "ein und starte Home Assistant neu.")])
    except Problem as e:
        steps.append([False, "Gespeichert, aber nicht neu geladen. " + str(e)])
    since = 0
    if body.get("train") or PENDING.exists():
        try:
            ok, msg, since = restart_stp()
            steps.append([ok, msg])
        except Problem as e:
            steps.append([False, "Speech-to-Phrase wurde nicht neu gestartet. " + str(e)])
    return {"rev": new, "steps": steps, "since": since}


def entities():
    out = template("[{% for s in states if s.domain in " + json.dumps(DOMAINS) + " %}{{ [s.entity_id, s.name, "
                   "area_name(s.entity_id) or '', s.state] | to_json }}{{ '' if loop.last else ',' }}{% endfor %}]")
    if not isinstance(out, list):
        raise Problem("Die Geräteliste konnte nicht gelesen werden.", 502)
    return out


def attributes(entity):
    """Nur die Listen, die der Editor zur Auswahl braucht."""
    if not re.fullmatch(r"[a-z_]+\.[a-z0-9_]+", entity):
        raise Problem("Ungültiger Gerätename.")
    a = ha("GET", "/states/" + entity).get("attributes", {})
    return {k: a[k] for k in ("source_list", "sound_mode_list", "options", "device_class", "zaehler", "liste", "event_types") if a.get(k)}


def snapshot(body):
    """Aktueller Zustand ausgewählter Geräte für „Szene aufnehmen“."""
    keep = ("brightness", "color_mode", "color_temp_kelvin", "rgb_color", "current_position", "temperature",
            "source", "source_list", "volume_level")
    want = set(body.get("entities", [])[:100])
    return {s["entity_id"]: {"state": s["state"], "attributes": {k: v for k, v in s["attributes"].items() if k in keep}}
            for s in ha("GET", "/states") if s["entity_id"] in want}


def report(body):
    """Vorschau eines Berichts mit echten Werten."""
    w, data = str(body.get("weather") or ""), {}
    if re.fullmatch(r"weather\.[a-z0-9_]+", w):
        try:
            data = ha("POST", "/services/weather/get_forecasts?return_response", {"entity_id": w, "type": "daily"})["service_response"]
        except (Problem, KeyError, TypeError):
            data = {}
    cal, ev = [c for c in body.get("calendars") or [] if re.fullmatch(r"calendar\.[a-z0-9_]+", str(c))][:20], {}
    if cal:
        day = str(template("{{ today_at('00:00').isoformat() }}"))
        ev = ha("POST", "/services/calendar/get_events?return_response",
                {"entity_id": cal, "start_date_time": day, "duration": {"days": 28}})["service_response"]
    pre = "{% set satz = " + json.dumps(str(body.get("satz") or "")) + " %}{% set wetter = " + json.dumps(data) + " %}{% set termine = " + json.dumps(ev) + " %}"
    return {"text": " ".join(str(template(pre + str(body.get("template", "")))).split())}


def ws_ask(*kinds):
    """Kurze Abfrage über die WebSocket-Schnittstelle, für Daten, die es sonst nicht gibt."""
    out = []
    with connect(WS, max_size=16_000_000, open_timeout=20) as ws:
        ws.recv(timeout=20)
        ws.send(json.dumps({"type": "auth", "access_token": TOKEN}))
        if json.loads(ws.recv(timeout=20))["type"] != "auth_ok":
            raise Problem("Anmeldung an Home Assistant fehlgeschlagen.", 502)
        for n, kind in enumerate(kinds, 1):
            ws.send(json.dumps({"id": n, **(kind if isinstance(kind, dict) else {"type": kind})}))
            while True:
                m = json.loads(ws.recv(timeout=200))
                if m.get("id") == n and m["type"] == "result":
                    out.append(m.get("result") if m["success"] else None)
                    break
    return out


def robot(entity):
    """Alles, was zu einem Saugroboter gehört, auch von seiner Station. Dazu die Aktionen, die er kennt."""
    if not re.fullmatch(r"vacuum\.[a-z0-9_]+", entity):
        raise Problem("Ungültiger Gerätename.")
    reg, dev = ws_ask("config/entity_registry/list", "config/device_registry/list")
    me = next((e for e in reg or [] if e["entity_id"] == entity), None)
    st = {s["entity_id"]: s for s in ha("GET", "/states")}
    out = []
    if me and me.get("device_id"):
        ids = {me["device_id"]} | {d["id"] for d in dev or [] if d.get("via_device_id") == me["device_id"]}
        uid = str(me.get("unique_id") or "")
        for e in reg:
            same = e.get("device_id") in ids or (
                len(uid) > 5 and e.get("config_entry_id") == me.get("config_entry_id") and uid in str(e.get("unique_id")))
            if not same or e["entity_id"] == entity:
                continue
            a = st.get(e["entity_id"], {}).get("attributes", {})
            out.append({"id": e["entity_id"], "key": e.get("translation_key") or "", "off": bool(e.get("disabled_by")),
                        "name": e.get("name") or e.get("original_name") or a.get("friendly_name") or e["entity_id"],
                        "class": a.get("device_class") or e.get("original_device_class") or "", "options": a.get("options") or []})
    a = st.get(entity, {}).get("attributes", {})
    return {"platform": (me or {}).get("platform", ""), "features": a.get("supported_features", 0),
            "fan": a.get("fan_speed_list") or [], "parts": out}


def energy():
    """Messwerte für Leistung, Energie und Ladestand, dazu die Solarquellen aus dem Energie-Dashboard."""
    l = [[s["entity_id"], s["attributes"].get("friendly_name", s["entity_id"]), s["attributes"].get("unit_of_measurement", ""), s["state"]]
         for s in ha("GET", "/states") if s["entity_id"].startswith("sensor.")
         and s["attributes"].get("unit_of_measurement") in ("W", "kW", "Wh", "kWh", "%")]
    try:
        src = (ws_ask("energy/get_prefs")[0] or {}).get("energy_sources", [])
    except Exception:  # noqa: BLE001 - nur eine Vorauswahl
        src = []
    return {"sensors": l, "solar": [x["stat_rate"] for x in src if x.get("type") == "solar" and x.get("stat_rate")]}


def topics():
    """MQTT-Ziele, die schon in Automationen und Skripten benutzt werden. Bleibt alles in Home Assistant."""
    root, found = FILE.parent.parent, {}
    files = [root / n for n in ("automations.yaml", "scripts.yaml", "configuration.yaml")] + sorted((root / "packages").rglob("*.yaml"))
    for f in files:
        if f == FILE or not f.is_file() or f.stat().st_size > 3_000_000:
            continue
        lines = f.read_text("utf-8", "replace").splitlines()
        for i, line in enumerate(lines):
            if "mqtt.publish" not in line:
                continue
            block, topic, payload = lines[max(0, i - 8):i + 16], "", ""
            for j, x in enumerate(block):
                m = re.match(r"^(\s*)(?:- )?(topic|payload):\s*(.*)$", x)
                if not m or (j > 8 and (m[2] == "topic" and topic)):
                    continue
                v = m[3].strip()
                if re.fullmatch(r"[|>][+-]?", v):
                    more = []
                    for y in block[j + 1:]:
                        if y.strip() and len(y) - len(y.lstrip()) <= len(m[1]):
                            break
                        more.append(y.strip())
                    v = " ".join(more).strip()
                elif len(v) > 1 and v[0] == v[-1] and v[0] in "'\"":
                    v = v[1:-1].replace("''", "'") if v[0] == "'" else v[1:-1].replace('\\"', '"')
                if m[2] == "topic":
                    topic = v
                elif not payload:
                    payload = v
            if topic and "{{" not in topic and "#" not in topic and "+" not in topic:
                if topic not in found or len(payload) > len(found[topic]):
                    found[topic] = payload[:500]
    return [[k, v] for k, v in sorted(found.items())]


def rooms():
    """Bereiche, Reinigungsmodus-Auswahlfelder und ob HA einzelne Räume reinigen kann."""
    areas = template("[{% for a in areas() %}{{ [a, area_name(a)] | to_json }}{{ '' if loop.last else ',' }}{% endfor %}]")
    modes = template("[{% for s in states.select if 'vac_and_mop' in (s.attributes.options or []) %}"
                     "{{ s.entity_id | to_json }}{{ '' if loop.last else ',' }}{% endfor %}]")
    vac = next((d["services"] for d in ha("GET", "/services") if d["domain"] == "vacuum"), {})
    return {"areas": sorted(areas, key=lambda a: a[1].lower()) if isinstance(areas, list) else [],
            "modes": modes if isinstance(modes, list) else [], "can": "clean_area" in vac}


def run_script(body):
    """Startet die Schritte eines Ereignisses zum Ausprobieren, nur eigene Skripte."""
    name = str(body.get("script", ""))
    if not re.fullmatch(r"sprache_[a-z0-9_]+", name):
        raise Problem("Ungültiger Name.")
    values = {k: str(body.get(k, ""))[:200] for k in ("geraet", "wert")}
    ha("POST", "/services/script/turn_on", {"entity_id": "script." + name,
                                            "variables": {"zahl": "", "satz": "", "satellit": "", **values}})
    return {"ok": True}


def try_out(body):
    text = str(body.get("text", "")).strip()
    if not text:
        raise Problem("Gib einen Satz ein.")
    r = ha("POST", "/conversation/process", {"text": text, "language": "de"}).get("response", {})
    return {"ok": r.get("response_type") != "error",
            "speech": r.get("speech", {}).get("plain", {}).get("speech", "")}


class Log:
    """Liest die letzten Sprachanfragen aus Home Assistant und merkt sich, was nicht geklappt hat."""

    REASONS = {"stt-no-text-recognized": "Die Spracherkennung hat keinen passenden Satz gefunden.",
               "no_intent_match": "Der Satz passt zu keinem Befehl.",
               "no_valid_targets": "Kein passendes Gerät gefunden oder nicht freigegeben.",
               "failed_to_handle": "Der Befehl wurde erkannt, die Ausführung schlug fehl.",
               "duplicate_wake_up_detected": None, "wake-word-timeout": None}

    def __init__(self):
        self.lock = threading.Lock()
        self.problem = ""
        try:
            self.entries = json.loads(LOGFILE.read_text("utf-8"))
        except (OSError, ValueError):
            self.entries = []
        self.seen = {e["id"] for e in self.entries}

    def store(self):
        tmp = LOGFILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.entries, ensure_ascii=False), "utf-8")
        os.replace(tmp, LOGFILE)

    def clear(self):
        with self.lock:
            self.entries = []
            self.store()
            shutil.rmtree(AUDIO, ignore_errors=True)

    @staticmethod
    def seconds(ev, a, b):
        try:
            t = [time_of(next(e for e in ev if e["type"] == x)["timestamp"]) for x in (a, b)]
            return round(max(0, t[1] - t[0]), 2)
        except (StopIteration, KeyError, ValueError):
            return None

    def parse(self, rid, ev):
        by = {e["type"]: e.get("data") or {} for e in ev}
        if "run-end" not in by:
            return None
        text = by.get("stt-end", {}).get("stt_output", {}).get("text") or by.get("intent-start", {}).get("intent_input") or ""
        resp = by.get("intent-end", {}).get("intent_output", {}).get("response", {})
        code = by.get("error", {}).get("code") or (resp.get("data", {}).get("code") if resp.get("response_type") == "error" else "")
        if code in self.REASONS and self.REASONS[code] is None:
            return None
        if not code and not resp:
            return None
        end = next((x for x in ("tts-end", "intent-end") if x in by), "")
        return {"id": rid, "time": time_of(ev[0]["timestamp"]), "text": text.strip(), "ok": not code,
                "reason": "" if not code else self.REASONS.get(code) or by.get("error", {}).get("message") or code,
                "answer": resp.get("speech", {}).get("plain", {}).get("speech", ""),
                "stt": self.seconds(ev, "stt-vad-end", "stt-end"), "intent": self.seconds(ev, "intent-start", "intent-end"),
                "tts": self.seconds(ev, "tts-start", "tts-end"), "total": self.seconds(ev, "stt-vad-end", end), "audio": False}

    def keep_audio(self, entry):
        """Passende Aufnahme zu einem Fehlversuch aufheben (die letzten 100)."""
        if not RECORDINGS.is_dir():
            return
        best = min(((abs(f.stat().st_mtime - entry["time"]), f) for f in RECORDINGS.rglob("01_stt-*.wav")), default=(99, None))
        if best[0] <= 20:
            AUDIO.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(best[1], AUDIO / (entry["id"] + ".wav"))
            entry["audio"] = True
            for f in sorted(AUDIO.glob("*.wav"), key=lambda f: f.stat().st_mtime)[:-100]:
                f.unlink()

    @staticmethod
    def tidy():
        """Home Assistant löscht seine Aufnahmen nie. Nur dessen Dateien im Aufnahmeordner werden entfernt."""
        days = options().get("aufnahmen_tage", 14)
        if not days or not RECORDINGS.is_dir():
            return
        for f in RECORDINGS.rglob("0?_*.wav"):
            if re.fullmatch(r"0[01]_(wake|stt)-.*\.wav", f.name) and time.time() - f.stat().st_mtime > days * 86400:
                f.unlink(missing_ok=True)

    def run(self):
        while True:
            try:
                if options().get("protokoll", True):
                    self.problem = ""
                    self.poll()
                else:
                    self.problem = "Das Protokoll ist in den Addon-Optionen ausgeschaltet."
            except Exception as e:  # noqa: BLE001 - z. B. während HA neu startet
                self.problem = "Protokoll gerade nicht lesbar: " + str(e)[:200]
            time.sleep(60)

    def poll(self):
        with connect(WS, max_size=16_000_000, open_timeout=20) as ws:
            json.loads(ws.recv(timeout=20))
            ws.send(json.dumps({"type": "auth", "access_token": TOKEN}))
            if json.loads(ws.recv(timeout=20))["type"] != "auth_ok":
                raise Problem("Anmeldung an Home Assistant fehlgeschlagen.")
            n = 0

            def ask(kind, **kw):
                nonlocal n
                n += 1
                ws.send(json.dumps({"id": n, "type": kind, **kw}))
                while True:
                    m = json.loads(ws.recv(timeout=30))
                    if m.get("id") == n and m["type"] == "result":
                        if not m["success"]:
                            raise Problem(m["error"]["message"])
                        return m["result"]

            last_tidy = 0
            while options().get("protokoll", True):
                for pl in ask("assist_pipeline/pipeline/list")["pipelines"]:
                    for run in ask("assist_pipeline/pipeline_debug/list", pipeline_id=pl["id"])["pipeline_runs"]:
                        rid = re.sub(r"[^\w-]", "", run["pipeline_run_id"])
                        if rid in self.seen:
                            continue
                        ev = ask("assist_pipeline/pipeline_debug/get", pipeline_id=pl["id"], pipeline_run_id=run["pipeline_run_id"])["events"]
                        if not any(e["type"] == "run-end" for e in ev):
                            continue
                        self.seen.add(rid)
                        entry = self.parse(rid, ev)
                        if entry:
                            if not entry["ok"]:
                                self.keep_audio(entry)
                            with self.lock:
                                self.entries = sorted([*self.entries, entry], key=lambda e: -e["time"])[:500]
                                self.store()
                if time.time() - last_tidy > 3600:
                    last_tidy = time.time()
                    self.tidy()
                time.sleep(float(os.environ.get("POLL", "20")))


def time_of(iso):
    return datetime.fromisoformat(iso).timestamp()


LOG = None


def backups():
    return [f.stem for f in sorted(BACKUPS.glob("*.yaml"), reverse=True)] if BACKUPS.exists() else []


def one_backup(name):
    if not re.fullmatch(r"\d{4}-\d\d-\d\d_\d\d-\d\d-\d\d", name) or not (BACKUPS / (name + ".yaml")).exists():
        raise Problem("Diese Sicherung gibt es nicht.", 404)
    return {"yaml": (BACKUPS / (name + ".yaml")).read_text("utf-8")}


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, data, kind="application/json"):
        raw = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind if kind.startswith("audio") else kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def handle_safe(self, fn):
        if self.client_address[0] not in ALLOWED:
            return self.reply(403, {"error": "Nur über Home Assistant erreichbar."})
        try:
            fn()
        except Problem as e:
            self.reply(e.code, {"error": str(e)})
        except BrokenPipeError:
            pass
        except Exception as e:  # noqa: BLE001 - Dienst soll weiterlaufen
            print("Fehler:", repr(e))
            self.reply(500, {"error": "Unerwarteter Fehler: " + str(e)})

    def do_GET(self):
        def run():
            u = urlparse(self.path)
            p = u.path.lstrip("/")
            if p == "api/state":
                t = read()
                self.reply(200, {"yaml": t, "rev": rev(t), "packages": packages_on()})
            elif p == "api/entities":
                self.reply(200, entities())
            elif p == "api/attributes":
                self.reply(200, attributes(parse_qs(u.query).get("entity", [""])[0]))
            elif p == "api/backups":
                self.reply(200, backups())
            elif p == "api/backup":
                self.reply(200, one_backup(parse_qs(u.query).get("name", [""])[0]))
            elif p == "api/rooms":
                self.reply(200, rooms())
            elif p == "api/robot":
                self.reply(200, robot(parse_qs(u.query).get("entity", [""])[0]))
            elif p == "api/energy":
                self.reply(200, energy())
            elif p == "api/trained":
                self.reply(200, trained(float(parse_qs(u.query).get("since", ["0"])[0] or 0)))
            elif p == "api/topics":
                self.reply(200, topics())
            elif p == "api/log":
                self.reply(200, {"entries": LOG.entries, "problem": LOG.problem, "recording": RECORDINGS.is_dir()})
            elif p == "api/audio":
                name = parse_qs(u.query).get("id", [""])[0]
                f = AUDIO / (name + ".wav")
                if not re.fullmatch(r"[\w-]+", name) or not f.exists():
                    raise Problem("Aufnahme nicht gefunden.", 404)
                self.reply(200, f.read_bytes(), "audio/wav")
            elif p in ("", "index.html", "js-yaml.min.js"):
                f = WWW / (p or "index.html")
                self.reply(200, f.read_bytes(), TYPES[f.suffix])
            else:
                self.reply(404, {"error": "Nicht gefunden"})
        self.handle_safe(run)

    def do_POST(self):
        def run():
            if self.headers.get_content_type() != "application/json":
                raise Problem("Falsches Format.", 415)
            n = int(self.headers.get("Content-Length") or 0)
            if n > 3_000_000:
                raise Problem("Die Datei ist zu groß.", 413)
            body = json.loads(self.rfile.read(n) or b"{}")
            p = urlparse(self.path).path.lstrip("/")
            if p == "api/save":
                self.reply(200, save(body))
            elif p == "api/train":
                with LOCK:
                    ok, msg, since = restart_stp(True)
                self.reply(200, {"ok": ok, "text": msg, "since": since})
            elif p == "api/report":
                self.reply(200, report(body))
            elif p == "api/snapshot":
                self.reply(200, snapshot(body))
            elif p == "api/log/clear":
                LOG.clear()
                self.reply(200, {"ok": True})
            elif p == "api/test":
                self.reply(200, try_out(body))
            elif p == "api/run":
                self.reply(200, run_script(body))
            else:
                self.reply(404, {"error": "Nicht gefunden"})
        self.handle_safe(run)

    def log_message(self, fmt, *args):
        if self.command == "POST":
            print(time.strftime("%H:%M:%S"), fmt % args)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8099"))
    DATA.mkdir(parents=True, exist_ok=True)
    LOG = Log()
    if connect:
        threading.Thread(target=LOG.run, daemon=True).start()
    else:
        LOG.problem = "Das Protokoll ist nicht verfügbar, ein Baustein fehlt."
    threading.Thread(target=agent_later, daemon=True).start()
    print("Sprachwerk läuft. Datei:", FILE)
    ThreadingHTTPServer(("", port), Handler).serve_forever()
