#!/usr/bin/env python3
"""Run the mod in a headless Zen with a throwaway profile and check behavior.

python3 test/verify.py [extra-mod-chrome.css]
"""
import base64, json, os, shutil, socket, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from install import install  # noqa: E402

ZEN = "/Applications/Zen.app/Contents/MacOS/zen"
PORT = 2899
OTHER = "00000000-0000-0000-0000-000000000001"
ELEMENT = "element-6066-11e4-a52e-4f735466cecf"

class Marionette:
    def __init__(self):
        deadline = time.time() + 60
        while True:
            try:
                self.sock = socket.create_connection(("127.0.0.1", PORT), timeout=60)
                break
            except OSError:
                if time.time() > deadline:
                    raise
                time.sleep(0.5)
        self.buf, self.n = b"", 0
        self._read()

    def _read(self):
        while b":" not in self.buf:
            self.buf += self.sock.recv(65536)
        size, rest = self.buf.split(b":", 1)
        while len(rest) < int(size):
            rest += self.sock.recv(65536)
        self.buf = rest[int(size):]
        return json.loads(rest[: int(size)])

    def cmd(self, name, params=None):
        self.n += 1
        data = json.dumps([0, self.n, name, params or {}]).encode()
        self.sock.sendall(str(len(data)).encode() + b":" + data)
        _, _, error, result = self._read()
        if error:
            raise RuntimeError(error)
        return result

    def js(self, script, *args):
        return self.cmd("WebDriver:ExecuteScript", {"script": script, "args": list(args)})["value"]

    def pointer(self, x, y, click=False):
        acts = [{"type": "pointerMove", "x": int(x), "y": int(y), "duration": 0}]
        if click:
            acts += [{"type": "pointerDown", "button": 0}, {"type": "pointerUp", "button": 0}]
        self.cmd("WebDriver:PerformActions", {"actions": [
            {"type": "pointer", "id": "mouse", "parameters": {"pointerType": "mouse"}, "actions": acts}]})
        time.sleep(0.7)

STATE = """
const t = window._test[arguments[0]], q = s => t.querySelector(s);
const info = e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e);
  return {display: c.display, visibility: c.visibility, x: r.x, y: r.y, w: r.width, h: r.height}; };
return {exists: t.isConnected, essential: t.getAttribute("zen-essential") === "true",
  pending: t.hasAttribute("pending"), selected: t.selected, url: t.linkedBrowser.currentURI.spec,
  tile: info(t), close: info(q(".tab-close-button")), dash: info(q(".tab-reset-button")),
  icon: info(q(".tab-icon-stack"))};
"""
failures = []

def check(label, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + label + (f"  {extra}" if not ok else ""))
    if not ok:
        failures.append(label)

def shown(b):
    return b["display"] != "none" and b["visibility"] == "visible" and b["w"] > 0

def center(b):
    return b["x"] + b["w"] / 2, b["y"] + b["h"] / 2

def main(extra_css):
    with socket.socket() as probe:
        if probe.connect_ex(("127.0.0.1", PORT)) == 0:
            sys.exit(f"Port {PORT} busy; is an old test instance still running?")
    profile = Path(tempfile.mkdtemp(prefix="zen-verify-"))
    prefs = {"marionette.port": PORT, "app.update.disabledForTesting": True,
             "zen.welcome-screen.seen": True, "datareporting.policy.dataSubmissionEnabled": False,
             "browser.shell.checkDefaultBrowser": False, "zen.view.compact.enable-at-startup": False}
    (profile / "user.js").write_text("".join(
        f"user_pref({json.dumps(k)}, {json.dumps(v)});\n" for k, v in prefs.items()))
    (profile / "prefs.js").write_text("")
    if extra_css:
        d = profile / "chrome" / "zen-themes" / OTHER
        d.mkdir(parents=True)
        shutil.copy(extra_css, d / "chrome.css")
        (profile / "zen-themes.json").write_text(json.dumps({OTHER: {
            "id": OTHER, "name": "other", "description": "", "author": "x", "version": "1", "enabled": True}}))
    proc = subprocess.Popen([ZEN, "--headless", "-no-remote", "-profile", str(profile),
                             "-marionette", "-remote-allow-system-access"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            env={**os.environ, "MOZ_REMOTE_ALLOW_SYSTEM_ACCESS": "1"})
    try:
        m = Marionette()
        m.cmd("WebDriver:NewSession")
        m.cmd("Marionette:SetContext", {"value": "chrome"})
        m.cmd("WebDriver:SetWindowRect", {"width": 1280, "height": 900})
        time.sleep(4)
        m.js("""
          window._test = {};
          for (const n of ["a", "b", "c", "plain"]) {
            const t = gBrowser.addTab("data:text/html,<title>" + n + "</title>" + n,
              {triggeringPrincipal: Services.scriptSecurityManager.getSystemPrincipal()});
            window._test[n] = t;
          }""")
        time.sleep(2)
        m.js("""for (const n of ["a", "b", "c"]) gZenPinnedTabManager.addToEssentials(window._test[n]);
                gBrowser.selectedTab = window._test.a; gBrowser.selectedTab = window._test.b;
                gBrowser.selectedTab = window._test.a;""")
        time.sleep(2)
        state = lambda n: m.js(STATE, n)

        def hover(n):
            m.pointer(*center(state(n)["tile"]))
            return state(n)

        def run_mods():
            m.js("""Services.prefs.setBoolPref("zen.mods.updated-value-observer",
                    !Services.prefs.getBoolPref("zen.mods.updated-value-observer", false));""")
            time.sleep(2)

        if extra_css:
            run_mods()
            s = hover("a")
            print(f"BEFORE (other mod only): X on active Essential = {shown(s['close'])}")
        install(profile)
        run_mods()

        for sidebar in (True, False):
            m.js('Services.prefs.setBoolPref("zen.view.sidebar-expanded", arguments[0]);', sidebar)
            time.sleep(2)
            tag = "expanded" if sidebar else "collapsed"
            m.pointer(900, 600)
            check(f"{tag}: no dash without hover", not shown(state("b")["dash"]))
            for n, what in (("a", "active"), ("b", "background")):
                s = hover(n)
                check(f"{tag}: {what} open Essential shows dash", shown(s["dash"]), s["dash"])
                check(f"{tag}: {what} Essential has no X", not shown(s["close"]), s["close"])
                check(f"{tag}: {what} favicon visible", s["icon"]["display"] != "none", s["icon"])
                t, d = s["tile"], s["dash"]
                cx, cy = center(t)
                check(f"{tag}: {what} dash in top-left, clear of centre",
                      d["x"] >= t["x"] - 1 and d["y"] >= t["y"] - 1
                      and (d["x"] + d["w"] <= cx or d["y"] + d["h"] <= cy), (t, d))
            s = hover("c")
            check(f"{tag}: never-loaded or open state of c consistent",
                  shown(s["dash"]) != s["pending"], (s["pending"], s["dash"]))

        m.js('Services.prefs.setBoolPref("zen.view.sidebar-expanded", true);')
        time.sleep(2)
        for n, what in (("b", "background"), ("a", "active")):
            if state(n)["pending"]:
                m.js("gBrowser.selectedTab = window._test[arguments[0]];", n)
                time.sleep(2)
            if what == "background":
                m.js("gBrowser.selectedTab = window._test.a;")
                time.sleep(1)
            s = hover(n)
            m.pointer(*center(s["dash"]), click=True)
            time.sleep(2)
            s = state(n)
            check(f"click dash on {what}: tab kept as Essential", s["exists"] and s["essential"], s)
            check(f"click dash on {what}: tab unloaded", s["pending"], s)
            check(f"click dash on {what}: not selected", not s["selected"], s)
            s = hover(n)
            check(f"closed {what} Essential: no dash, no X",
                  not shown(s["dash"]) and not shown(s["close"]), s)

        m.pointer(*center(state("b")["tile"]), click=True)
        time.sleep(3)
        s = state("b")
        check("clicking a closed Essential reopens it", not s["pending"] and s["selected"], s)

        m.js("gBrowser.selectedTab = window._test.a;")
        time.sleep(2)
        s = hover("b")
        shot = Path(tempfile.gettempdir()) / "zen-essential-dash.png"
        shot.write_bytes(base64.b64decode(m.cmd("WebDriver:TakeScreenshot", {"full": False})["value"]))
        print(f"Screenshot: {shot}")
        x, y = map(int, center(s["dash"]))
        down_up = [{"type": "pointerDown", "button": 0}, {"type": "pointerUp", "button": 0}]
        m.cmd("WebDriver:PerformActions", {"actions": [{"type": "pointer", "id": "mouse",
              "parameters": {"pointerType": "mouse"},
              "actions": [{"type": "pointerMove", "x": x, "y": y, "duration": 0}, *down_up,
                          {"type": "pause", "duration": 80}, *down_up]}]})
        time.sleep(3)
        s = state("b")
        print(f"INFO double-click on dash: unloaded={s['pending']} selected={s['selected']}")
        check("double-click on dash: tab kept as Essential", s["exists"] and s["essential"], s)
        if s["pending"]:
            m.js("gBrowser.selectedTab = window._test.b;")
            time.sleep(2)

        m.js('Services.prefs.setStringPref("zen.pinned-tab-manager.close-shortcut-behavior", "close");')
        time.sleep(1)
        s = hover("b")
        check('behavior "close": dash hidden', not shown(s["dash"]) and not shown(s["close"]), s)
        m.cmd("Marionette:Quit")
        proc.wait(timeout=30)
    finally:
        if proc.poll() is None:
            proc.kill()
        # Zen's launcher can exit and leave a child behind: stop whatever uses this temp profile.
        subprocess.run(["pkill", "-f", str(profile)])
        time.sleep(1)
        shutil.rmtree(profile, ignore_errors=True)
    print(f"{len(failures)} failure(s)")
    sys.exit(1 if failures else 0)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
