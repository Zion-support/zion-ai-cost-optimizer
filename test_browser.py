"""Real Chromium tests for the local scenario calculator; no external requests."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parent
LOCALES = (
 ("en","en","index.html","en-US"), ("pt-BR","pt","index-pt-br.html","pt-BR"),
 ("es","es","index-es.html","es-ES"), ("fr","fr","index-fr.html","fr-FR"),
 ("de","de","index-de.html","de-DE"),
)
def check(browser, width, locale):
    lang, route, file, fmt = locale
    page = browser.new_page(viewport={"width":width,"height":800}, reduced_motion="reduce")
    network, errors = [], []
    page.on("request", lambda req: network.append(req.url) if req.url.startswith(("https://","http://")) else None)
    page.on("pageerror", lambda err: errors.append(str(err)))
    finops = "https://ziontechgroup.com/zion-ai-finops/" + ("" if route == "en" else route + "/") + "#cost-per-accepted"
    def route_handler(r):
        if r.request.url == finops.split("#")[0]:
            assert r.request.method == "GET" and r.request.post_data is None
            r.fulfill(status=200, content_type="text/html; charset=utf-8", body=f'<!doctype html><html lang="{lang}"><main><h1 id="cost-per-accepted">FinOps example fixture</h1></main></html>')
        elif r.request.url.startswith(("http://","https://")):
            r.abort()
        else:
            r.continue_()
    page.route("**/*", route_handler)
    start = (ROOT/file).as_uri()
    page.goto(start)
    expect(page.locator("html")).to_have_attribute("lang", lang)
    expect(page.locator("nav a[aria-current='page']")).to_have_attribute("hreflang",lang)
    for l, _, f, _ in LOCALES:
        expect(page.locator(f'nav a[lang="{l}"]')).to_have_attribute("href",f)
    expect(page.locator(f'header a[href="https://ziontechgroup.com/{route}/discovery/#dq"]')).to_be_visible()
    spend, idle, rights, commit = [page.locator("#"+i) for i in ("spend","idle","rights","commit")]
    button = page.locator("form button")
    output = page.locator("#out")
    initial = output.inner_text()
    for _ in range(12):
        page.keyboard.press("Tab")
        if spend.evaluate("(e)=>document.activeElement===e"):
            break
    expect(spend).to_be_focused()
    spend.fill("10000")
    page.keyboard.press("Tab")
    expect(idle).to_be_focused()
    idle.fill("10")
    page.keyboard.press("Tab")
    expect(rights).to_be_focused()
    rights.fill("5")
    page.keyboard.press("Tab")
    expect(commit).to_be_focused()
    commit.fill("0")
    page.keyboard.press("Tab")
    expect(button).to_be_focused()
    page.keyboard.press("Enter")
    money = lambda amount: page.evaluate("([fmt,n]) => new Intl.NumberFormat(fmt,{style:'currency',currency:'USD'}).format(n)",[fmt,amount])
    expect(output).to_contain_text(money(1450))
    expect(output).to_contain_text(money(8550))
    expect(page).to_have_url(start)
    spend.fill("0")
    expect(output).to_have_text(initial)
    button.focus()
    page.keyboard.press("Enter")
    expect(output).to_contain_text(money(0))
    assert "NaN" not in output.inner_text() and "Infinity" not in output.inner_text()
    idle.fill("101")
    expect(output).to_have_text(initial)
    button.focus()
    page.keyboard.press("Enter")
    assert idle.evaluate("(e)=>e.validity.rangeOverflow")
    expect(output).to_have_text(initial)
    expect(page).to_have_url(start)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), f"overflow {lang} {width}"
    assert not network, network
    assert not errors, errors
    # New separate navigation contract: fresh defaults, no calculation or submission.
    page.goto("about:blank")
    page.goto(start)
    for field, value in zip((spend,idle,rights,commit),("10000","10","5","0")):
        expect(field).to_have_value(value)
    expect(output).to_have_text(initial)
    link = page.locator("#finops-link")
    expect(link).to_have_attribute("href",finops)
    expect(link).to_have_attribute("lang",lang)
    expect(link).to_have_attribute("hreflang",lang)
    for _ in range(20):
        page.keyboard.press("Tab")
        if link.evaluate("(e)=>document.activeElement===e"):
            break
    expect(link).to_be_focused()
    page.keyboard.press("Enter")
    expect(page).to_have_url(finops)
    expect(page.locator("html")).to_have_attribute("lang",lang)
    expect(page.locator("#cost-per-accepted")).to_be_visible()
    assert network == [finops.split("#")[0]], network
    page.go_back()
    expect(page).to_have_url(start)
    for field, value in zip((spend,idle,rights,commit),("10000","10","5","0")):
        expect(field).to_have_value(value)
    expect(output).to_have_text(initial)
    assert not errors, errors
    print(f"Chromium {lang} {width}px: native FinOps GET-only keyboard roundtrip, original defaults and output unchanged")
    page.close()
    print(f"Chromium {lang} {width}px: keyboard inputs, sequential arithmetic, zero, stale output, native validation, offline, layout OK")
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width in (200,390,1366):
        for locale in LOCALES:
            check(browser,width,locale)
    browser.close()
