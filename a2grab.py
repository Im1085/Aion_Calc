"""A2 Stat Grabber - reads your AION 2 stat screens and copies them for the damage calculator.

How to use
  1. Run "A2 Stat Grabber.bat" (first run installs what it needs, about 1-2 minutes).
  2. In game, open the character window and click through every stats tab/page
     (main, detailed, PvP, special...). Pause about a second on each one.
     The console lists each stat it reads.
  3. Go to the calculator and press Ctrl+V anywhere on the page.

Everything runs on your PC: screenshots are read with an offline OCR model
and never saved or sent anywhere. It only looks at the screen while the
AION 2 window is in front. It does not touch the game's memory or network.

Options
  --any          read whatever window is in front (not only AION 2)
  --title TEXT   match a different game window title (default: aion)
  --reset        start with an empty list (default: also starts empty each run)
"""
import ctypes, re, sys, time, hashlib, argparse

def need(mod, pkg):
    try:
        return __import__(mod)
    except ImportError:
        print(f"Missing {pkg}. Run: py -m pip install {pkg}")
        sys.exit(1)

mss = need("mss", "mss")
np = need("numpy", "numpy")
pyperclip = need("pyperclip", "pyperclip")
try:
    from rapidocr_onnxruntime import RapidOCR
except ImportError:
    print("Missing rapidocr_onnxruntime. Run: py -m pip install rapidocr_onnxruntime")
    sys.exit(1)

# Words that appear in AION 2 stat names; a line must contain one to count.
STAT_WORDS = (
    "attack", "defense", "defence", "accuracy", "evasion", "critical", "crit", "block", "penetration",
    "boost", "tolerance", "resist", "perfect", "multi", "hp", "mp", "speed", "healing", "heal",
    "regeneration", "restoration", "endurance", "parry", "damage", "might", "dexterity", "intelligence",
    "constitution", "precision", "willpower", "power", "strike", "double", "chance", "recovery",
    "stun", "knockdown", "status", "cooldown", "casting", "amplification", "piercing", "concentration",
)
PAIR = re.compile(r"([A-Za-z][A-Za-z .'\-\[\]/()]*?)\s*[:=]?\s*([+\-]?\d[\d,]*(?:\.\d+)?\s*%?)")


def setup_dpi():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def front_window():
    """Return (title, (left, top, width, height)) of the window in front, or None."""
    try:
        u = ctypes.windll.user32
    except AttributeError:
        return None
    h = u.GetForegroundWindow()
    if not h:
        return None
    n = u.GetWindowTextLengthW(h)
    buf = ctypes.create_unicode_buffer(n + 1)
    u.GetWindowTextW(h, buf, n + 1)

    class RECT(ctypes.Structure):
        _fields_ = [("l", ctypes.c_long), ("t", ctypes.c_long), ("r", ctypes.c_long), ("b", ctypes.c_long)]

    rc = RECT()
    u.GetWindowRect(h, ctypes.byref(rc))
    w, hh = rc.r - rc.l, rc.b - rc.t
    if w < 200 or hh < 200:
        return None
    return buf.value, (rc.l, rc.t, w, hh)


def rows_from_ocr(result):
    """Group OCR boxes into text rows (left to right)."""
    boxes = []
    for box, text, score in result or []:
        if float(score) < 0.5:
            continue
        ys = [p[1] for p in box]
        xs = [p[0] for p in box]
        boxes.append(((min(ys) + max(ys)) / 2, max(ys) - min(ys), min(xs), text.strip()))
    boxes.sort()
    rows = []
    for yc, h, x, t in boxes:
        if rows and abs(rows[-1]["y"] - yc) < max(6, 0.55 * h):
            rows[-1]["items"].append((x, t))
        else:
            rows.append({"y": yc, "items": [(x, t)]})
    out = []
    for r in rows:
        items = sorted(r["items"])
        out.append(items)
    return out


def fix_name(n):
    """Undo OCR quirks: 'PvEAttack' -> 'PvE Attack', 'Multi-HitChance' -> 'Multi-Hit Chance', 'PyP' -> 'PvP'."""
    n = re.sub(r"\bP[yv]([PE])", r"Pv\1", n)
    n = re.sub(r"(Pv[PE])(?=[A-Z])", r"\1 ", n)
    n = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", n)
    n = re.sub(r"\bPv ([PE])\b", r"Pv\1", n)
    n = n.replace(".", " ")
    return re.sub(r"\s+", " ", n).strip(" :-")


def stat_pairs(rows):
    """Turn OCR rows into (name, value) pairs. Handles two stat columns per row."""
    found = []
    for items in rows:
        line = "  ".join(t for _, t in items)
        for m in PAIR.finditer(line):
            name = fix_name(m.group(1))
            val = m.group(2).replace(" ", "")
            low = name.lower()
            if len(name) < 2 or len(name) > 40:
                continue
            if not any(w in low for w in STAT_WORDS):
                continue
            val = re.sub(r",(\d{1,2})(%?)$", r".\1\2", val)  # OCR reads 35.3% as 35,3%
            found.append((name, val))
    # a stat screen lists each stat once; a name repeated with different values is a table (e.g. a DPS meter)
    seen = {}
    for n, v in found:
        seen.setdefault(n.lower(), set()).add(v)
    return [(n, v) for n, v in found if len(seen[n.lower()]) == 1]


def main():
    ap = argparse.ArgumentParser(description="Read AION 2 stat screens for the damage calculator.")
    ap.add_argument("--any", action="store_true", help="read any window in front, not only AION 2")
    ap.add_argument("--title", default="aion", help="part of the game window title (default: aion)")
    ap.add_argument("--reset", action="store_true", help="start empty (default behaviour)")
    a = ap.parse_args()

    setup_dpi()
    print(__doc__.split("Options")[0])
    print("Loading the OCR model...")
    ocr = RapidOCR()
    stats = {}
    last_hash = None
    shown_wait = False
    print("Ready. Open your stat screens in AION 2. Press Ctrl+C here to quit.\n")
    with mss.mss() as sct:
        while True:
            try:
                fw = front_window()
                if fw is None:
                    region = sct.monitors[1]
                    title = ""
                else:
                    title, (l, t, w, h) = fw
                    region = {"left": l, "top": t, "width": w, "height": h}
                if not a.any and a.title.lower() not in title.lower():
                    if not shown_wait:
                        print("  (waiting for the AION 2 window to be in front...)")
                        shown_wait = True
                    time.sleep(0.7)
                    continue
                shown_wait = False
                img = np.array(sct.grab(region))[:, :, :3]
                small = img[::8, ::8]
                hsh = hashlib.md5(small.tobytes()).hexdigest()
                if hsh == last_hash:
                    time.sleep(0.4)
                    continue
                last_hash = hsh
                result, _ = ocr(img)
                pairs = stat_pairs(rows_from_ocr(result))
                if len(pairs) < 3:  # not a stats screen
                    continue
                new = 0
                for name, val in pairs:
                    if stats.get(name) != val:
                        new += 1
                    stats[name] = val
                if new:
                    text = "A2 Stat Grabber\n" + "\n".join(f"{k}: {v}" for k, v in stats.items())
                    pyperclip.copy(text)
                    print(f"+{new} -> {len(stats)} stats copied. " + ", ".join(f"{n} {v}" for n, v in pairs[:6]) + (" ..." if len(pairs) > 6 else ""))
            except KeyboardInterrupt:
                print("\nDone. The last list is still on your clipboard.")
                return
            except Exception as e:  # keep running on a bad frame
                print("  skipped a frame:", e)
                time.sleep(1)


if __name__ == "__main__":
    main()
