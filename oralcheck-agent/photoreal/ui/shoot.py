import pathlib
from playwright.sync_api import sync_playwright
H=pathlib.Path(__file__).resolve().parent; O=H.parent/"out"
with sync_playwright() as p:
    import sys
    b=p.chromium.launch(); c=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2.5,is_mobile=True,has_touch=True)
    c.route("**/*google*",lambda r:r.abort()); c.route("**/_vercel/**",lambda r:r.abort())          # do not count as a visit
    g=c.new_page(); g.goto((H/"profile.html").as_uri()); g.wait_for_timeout(600); g.screenshot(path=O/"ui_profile.png"); print("link",g.locator("#link").bounding_box())
    if "all" not in sys.argv: b.close(); raise SystemExit
    g.goto("https://oralcheck.org/?notrack=1"); g.wait_for_timeout(3500); g.screenshot(path=O/"ui_home.png")
    a=g.get_by_role("link",name="Check your risk").first; print("cta",a.bounding_box()); a.click(); g.wait_for_url("**/screener**"); g.wait_for_timeout(2500); g.screenshot(path=O/"ui_screener.png"); b.close()
