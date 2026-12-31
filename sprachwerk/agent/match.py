"""Ähnlichsten Satz finden. Ohne Home Assistant nutzbar, damit es sich einzeln testen lässt."""
import re

# Diese Wörter entscheiden über die Bedeutung. Sie müssen in beiden Sätzen gleich sein, hier wird nie geraten.
FEST = set("""an ein aus ab auf zu nicht kein keine keinen nie alle alles heute morgen übermorgen gestern lauter leiser leise laut heller
dunkler wärmer kälter mehr weniger nächste nächster nächstes nächsten vorige voriger voriges letzte letzter weiter zurück stopp stoppe
start starte lösche löschen anlassen anschalten einschalten ausschalten hoch runter links rechts diese woche montag dienstag mittwoch
donnerstag freitag samstag sonntag ja nein halb viertel""".split())
# Kleine Wörter, die leicht verschluckt oder verwechselt werden
KLEIN = set("""es das der die den dem des ist is ne n im in am ums um mir uns mich ich wir du dir er sie so da denn eigentlich mal bitte
jetzt doch gerade bei von vom zum zur einen einem einer eine""".split())


def _clean(text):
    text = text.lower().replace("’", "'").replace("`", "'").replace("´", "'").replace("'", "")
    words = re.sub(r"[^a-zäöüß0-9 ]", " ", text).split()
    while len(words) > 1 and words[0] in ("okay", "ok", "hey", "nabu"):
        words = words[1:]
    return words


def _sound(word):
    for a, b in (("ä", "e"), ("ß", "s"), ("sch", "$"), ("th", "t"), ("ph", "f"), ("dt", "t"), ("ck", "k"), ("ie", "i"), ("ai", "ei"),
                 ("äu", "eu"), ("y", "i"), ("v", "f"), ("c", "k"), ("z", "s"), ("d", "t"), ("b", "p"), ("g", "k")):
        word = word.replace(a, b)
    word = re.sub(r"(?<=[aeiouöü])h", "", word)
    return re.sub(r"(.)\1+", r"\1", word)


def _dist(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def _ratio(a, b):
    n = max(len(a), len(b))
    return 1 - _dist(a, b) / n if n else 1.0


def _near(a, b):
    """Kann a ein Verhörer von b sein?"""
    if a in KLEIN and b in KLEIN:
        return True
    r = max(_ratio(a, b), _ratio(_sound(a), _sound(b)))
    if min(len(a), len(b)) <= 3:
        return a[0] == b[0] and abs(len(a) - len(b)) <= 1 or r >= 0.66
    return r >= 0.5


def _align(a, b):
    """Kosten, um a Wort für Wort in b zu überführen, oder None, wenn ein wichtiges Wort nicht passt."""
    inf = 9e9

    def weg(w):
        return 0.4 if w in KLEIN else inf

    n, m = len(a), len(b)
    t = [[inf] * (m + 1) for _ in range(n + 1)]
    t[0][0] = 0.0
    for i in range(n + 1):
        for j in range(m + 1):
            if i:
                t[i][j] = min(t[i][j], t[i - 1][j] + weg(a[i - 1]))
            if j:
                t[i][j] = min(t[i][j], t[i][j - 1] + weg(b[j - 1]))
            if i and j:
                x, y = a[i - 1], b[j - 1]
                c = 0.0 if x == y else inf if x in FEST or y in FEST else 0.3 if x in KLEIN and y in KLEIN else 0.6 if _near(x, y) else inf
                t[i][j] = min(t[i][j], t[i - 1][j - 1] + c)
    return None if t[n][m] >= inf else t[n][m]


class Matcher:
    def __init__(self, data):
        self.zahl = {str(k): str(v) for k, v in data.get("z", {}).items()}
        self.fest = FEST | set(self.zahl.values())
        self.fuell = {w for w in data.get("f", []) if " " not in w and w not in FEST}
        self.rows, self.index = [], {}
        for key, text in data.get("s", []):
            tok = self.tokens(text)
            if not tok:
                continue
            n = len(self.rows)
            joined = "".join(tok)
            self.rows.append((key, text, tok, self._key(tok), joined, _sound(joined)))
            for g in self._grams(joined):
                self.index.setdefault(g, []).append(n)

    def tokens(self, text):
        text = re.sub(r"(\d) *%", r"\1 prozent", text)
        tok = [self.zahl.get(w, w) for w in _clean(text)]
        rest = [w for w in tok if w not in self.fuell]
        return rest or tok

    def _key(self, tok):
        return tuple(sorted(w for w in tok if w in self.fest))

    @staticmethod
    def _grams(s):
        s = "_" + s + "_"
        return {s[i:i + 2] for i in range(len(s) - 1)}

    def find(self, text, need=0.78, gap=0.04):
        """(Befehl, Satz, Güte) oder None. Bei zwei gleich guten Befehlen lieber keiner."""
        tok = self.tokens(text)
        joined = "".join(tok)
        if len(joined) < 5 or not self.rows:
            return None
        key, sound, hits = self._key(tok), _sound(joined), {}
        for g in self._grams(joined):
            for n in self.index.get(g, ()):
                hits[n] = hits.get(n, 0) + 1
        pool = [n for n in hits if self.rows[n][3] == key]
        pool.sort(key=lambda n: hits[n] / (len(self.rows[n][4]) + len(joined)), reverse=True)
        best = {}
        for n in pool[:80]:
            cmd, sent, t, _, j, s = self.rows[n]
            if j == joined:
                score = 1.0
            else:
                cost = _align(tok, t)
                if cost is None:
                    continue
                score = max(_ratio(joined, j), _ratio(sound, s)) - 0.03 * cost
            if score > best.get(cmd, (0, ""))[0]:
                best[cmd] = (score, sent)
        top = sorted(((s, c, x) for c, (s, x) in best.items()), reverse=True)
        if not top or top[0][0] < need or (len(top) > 1 and top[0][0] - top[1][0] < gap):
            return None
        return top[0][1], top[0][2], round(top[0][0], 2)
