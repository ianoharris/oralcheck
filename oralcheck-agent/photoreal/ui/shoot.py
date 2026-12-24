"""Phone screens for the reel ending, at iPhone size (402 x 874 pt, 3x). python3.11 photoreal/ui/shoot.py [all]   "all" also re-shoots the site."""
import json, pathlib, sys
from playwright.sync_api import sync_playwright
H = pathlib.Path(__file__).resolve().parent; O = H.parent / "out"; J = O / "ui.json"; pos = json.loads(J.read_text()) if J.exists() else {}
TOP = 59 + 46                                                     # status bar, then the in-app browser bar
mid = lambda b, dy=0: [b["x"] + b["width"] / 2, b["y"] + dy + b["height"] / 2]
with sync_playwright() as p:
    b = p.chromium.launch(); new = lambda h: b.new_context(viewport={"width": 402, "height": h}, device_scale_factor=3, is_mobile=True, has_touch=True)
    c = new(874); g = c.new_page()
    if "all" in sys.argv:
        s = new(874 - TOP); s.route("**/*google*", lambda r: r.abort()); s.route("**/_vercel/**", lambda r: r.abort()); w = s.new_page()      # do not count as a visit
        w.goto("https://oralcheck.org/?notrack=1"); w.wait_for_timeout(3000); w.screenshot(path=O / "site_home.png"); a = w.get_by_role("link", name="Check your risk").first; pos["cta"] = mid(a.bounding_box(), TOP)
        a.click(); w.wait_for_url("**/screener**"); w.wait_for_timeout(2000); w.screenshot(path=O / "site_screener.png")
        for n in ("home", "screener"): g.goto((H / "browser.html").as_uri() + f"#site_{n}"); g.reload(); g.wait_for_timeout(500); g.screenshot(path=O / f"ui_{n}.png")
    g.goto((H / "profile.html").as_uri()); g.wait_for_timeout(600); g.screenshot(path=O / "ui_profile.png"); q = g.locator("#link").bounding_box(); pos["link"] = mid(q); pos["box"] = [q["x"], q["y"], q["x"] + q["width"], q["y"] + q["height"]]
    J.write_text(json.dumps(pos)); print(pos); b.close()
