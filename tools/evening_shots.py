#!/usr/bin/env python3
"""Takes the captures of the home page's school night (site/README.md, "The
captures"), each at the hour it is shown for: one evening, played for real.

    python3 tools/evening_shots.py console <PlayGuard's simulator> <its version> <Pulka's simulator> [language...]
    python3 tools/evening_shots.py phone <boreale-ha's folder> [language...]

`console`, from the two simulators' addresses (served locally, or the published
ones), PlayGuard's the published release's, since the page shows what a console
gets today (`gh release download v1.4.0 -p playguard-simulator.zip`, unzipped):

    17:00  Pulka's catalogue                               evening-pick-<theme>.webp, pulka[-phone]-<theme>.webp
    18:20  PlayGuard, 1 h 20 played of 2 h, before the 15 minutes  playguard[-phone]-<theme>.webp
    19:15  the child's screen, the day's 2 h 15 all played evening-stop.webp
    21:00  the day's activity                              evening-day.webp

`phone`, from a real Home Assistant with the integration, which boreale-ha's
tools/capture_home_assistant.py starts (its head says what it needs; check out
its latest release first):

    18:50  10 minutes left, and the buttons that add some  evening-more-<theme>.webp

The last two of `console` are dark in both themes: it is night by then.
Needs Playwright for Python with Chromium (PLAYWRIGHT_CHROMIUM=<path> for a
browser of its own) and Pillow.
"""
import asyncio
import calendar
import io
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "assets" / "shots"
sys.path[:0] = [str(ROOT / "library" / "boreale-site"), str(ROOT / "library" / "boreale-site" / "tools")]
import boreale_site as boreale  # noqa: E402

THEMES = ("light", "dark")
JOBS = 3
EVENING = (800, 600)  # the four pictures' size
WHOLE = (0, 0, 1280, 720)
# The part of the app's 1280x720 screen each picture shows: x, y, width, height.
PICK = (161, 178, 513, 385)
STOP = (390, 132, 501, 376)
DAY = (98, 150, 384, 288)
GREETING = b'"motd": "Welcome to Pulka\'s demo shelf: made-up games, installed on a simulated console."'
PHONE = {"playguard": (100, 85, 640, 560), "pulka": (163, 178, 505, 442)}


def day_at(hour: int, minute: int) -> datetime:
    """Thursday, October 8, the simulators' day."""
    return datetime(2026, 10, 8, hour, minute, tzinfo=timezone.utc)


def save(png: bytes, language: str, name: str, size: tuple, box: tuple = WHOLE) -> None:
    from PIL import Image

    target = OUT / boreale.folder(language) / f"{name}.webp"
    target.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(io.BytesIO(png)) as image:
        scale = image.width / WHOLE[2]
        x, y, w, h = (n * scale for n in box)
        image.convert("RGB").resize(size, Image.Resampling.LANCZOS, box=(x, y, x + w, y + h)).save(
            target, "WEBP", quality=84, method=6)


def at_home(route) -> None:
    """The simulator's files with its demo server as a family's own: on this network, without the demo's greeting. Each
    text keeps its length, since the files are read at fixed places."""
    data = route.fetch().body()
    if data.count(GREETING) != 1:
        raise SystemExit("Pulka's demo server has changed: its greeting is not there once")
    data = data.replace(GREETING, b'"motd": ""'.ljust(len(GREETING)))
    data = data.replace(b'"count_wan"', b'"count_off"').replace(b'"count_lan"', b'"count_wan"')
    route.fulfill(body=data, content_type="application/octet-stream")


def console(app: str, base: str, version: str, language: str, theme: str, moment: str = "") -> None:
    """One simulator, opened at its hour; with a `moment` of the evening, PlayGuard goes on to it."""
    import capture_shots
    from playwright.sync_api import sync_playwright

    start = day_at(17, 0) if app == "pulka" else day_at(18, 20)
    url = capture_shots.simulator_url(app, version, base, None, language, theme)
    url = url.replace(f"now={capture_shots.NOW}", f"now={calendar.timegm(start.timetuple())}")
    if app == "playguard":  # a console in order: its clock set, its games sound, Nintendo's app unlinked
        url += "&accurate=1&games_ok=1&unpaired=1"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM") or None,
            args=["--no-proxy-server", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        context = browser.new_context(viewport={"width": 1600, "height": 1000}, device_scale_factor=2, locale="en-US",
                                      timezone_id="UTC", reduced_motion="reduce")
        if app == "pulka":
            context.route("**/pulka.data*", at_home)
        context.clock.set_fixed_time(start)
        page = context.new_page()
        first = capture_shots.capture(page, app, url)
        # The page rounds the console's screen: its corners would show the page behind.
        page.evaluate("for (let e = document.getElementById('canvas'); e; e = e.parentElement) e.style.borderRadius = '0'")
        png = capture_shots.in_page(page, app, first)
        if moment:
            evening(capture_shots, context, page, language, moment)
        else:
            save(png, language, f"{app}-{theme}", (1600, 900) if app == "playguard" else (1280, 720))
            save(png, language, f"{app}-phone-{theme}", (800, 700), PHONE[app])
        if app == "pulka":
            save(png, language, f"evening-pick-{theme}", EVENING, PICK)
        browser.close()


def evening(capture_shots, context, page, language: str, moment: str) -> None:
    """From 18:20: fifteen minutes more, then the time that runs out ("stop") or the day once it is over ("day")."""
    def press(*keys, wait=700):
        for key in keys:
            page.keyboard.press(key)
            page.wait_for_timeout(wait)

    press("Enter", "ArrowRight", "Enter")  # +15 min, "Unlock and apply"
    page.wait_for_timeout(7000)  # its message goes
    # The simulator's game goes on past the limit, a console's is suspended: nothing more is played after 19:15.
    if moment == "stop":
        press("ArrowDown", "ArrowRight", "Enter", wait=900)  # the child's screen
        when, box = day_at(19, 15), STOP
    else:
        press("ArrowLeft", "ArrowDown", "ArrowDown", "Enter", "ArrowRight", wait=900)  # Activity
        when, box = day_at(21, 0), DAY
    context.clock.set_fixed_time(when)  # the footer's clock is the browser's
    page.evaluate("moveTime(55 * 60)")
    page.locator("#canvas").focus()
    page.wait_for_timeout(2500)
    if moment == "day":
        press("x", wait=2500)  # Refresh
    save(capture_shots.still(page, moment), language, f"evening-{moment}", EVENING, box)


def consoles(playguard: str, version: str, pulka: str, only: list) -> None:
    # Playwright's sync API is one browser to a thread.
    with ThreadPoolExecutor(JOBS) as pool:
        work = {pool.submit(console, *one): " ".join(one[3:]) for language in only or boreale.CODES for one in (
            *(("playguard", playguard, version, language, theme) for theme in THEMES),
            *(("playguard", playguard, version, language, "dark", moment) for moment in ("stop", "day")),
            *(("pulka", pulka, "0.0.0", language, theme) for theme in THEMES))}
        for job, what in work.items():
            job.result()
            print(what, flush=True)


def phone(repository: str, only: list) -> None:
    """Home Assistant's: boreale-ha's own tool starts it, with one console and one card of ours."""
    sys.path.insert(0, str(Path(repository) / "tools"))
    import capture_home_assistant as ha

    made = ha.documents

    def documents(console: str, name: str, played: int, limit: int, *rest) -> dict:
        return made(console, name, *((110, 120) if console == ha.LIVING else (played, limit)), *rest)  # only this one is shown

    ha.documents = documents

    def card(texts: dict) -> dict:
        def extra(name: str, button: str) -> dict:
            target = {"entity_id": f"button.living_room_extra_time_{button}"}
            return {"type": "button", "name": name, "show_icon": False, "grid_options": {"columns": 4, "rows": 1},
                    "tap_action": {"action": "perform-action", "perform_action": "button.press", "target": target}}

        minutes = "+" + texts["shot_min"]
        cards = [{"type": "gauge", "entity": "sensor.living_room_screen_time_remaining", "name": texts["shot_left"], "min": 0,
                  "max": 120, "severity": {"green": 30, "yellow": 10, "red": 0}, "grid_options": {"columns": 12, "rows": 3}},
                 extra(minutes.replace("{n}", "15"), "15_min"), extra(minutes.replace("{n}", "30"), "30_min"),
                 extra("+" + texts["shot_hour"].replace("{n}", "1"), "1_h")]
        return {"title": texts["shot_home"], "path": "v", "type": "sections", "max_columns": 1,
                "sections": [{"type": "grid", "cards": cards}]}

    ha.dashboards = lambda texts: {"dashboard": card(texts), "rules": card(texts), "history": card(texts)}
    ready = ha.READY.replace("(name === 'rules' || at('canvas').length > 0)", "at('ha-gauge').length > 0")

    async def capture(browser, tokens, out, code, language) -> None:
        for theme in THEMES:
            context = await browser.new_context(viewport={"width": 400, "height": 700}, device_scale_factor=2, color_scheme=theme,
                                                locale=code, timezone_id="Europe/Paris", reduced_motion="reduce")
            session = json.dumps({**tokens, "hassUrl": ha.URL, "clientId": ha.CLIENT, "expires": 0})
            await context.add_init_script(
                f"localStorage.hassTokens={json.dumps(session)};localStorage.selectedLanguage={json.dumps(json.dumps(language))};"
                "localStorage.dockedSidebar='\"always_hidden\"'")
            page = await context.new_page()
            await page.goto(f"{ha.URL}/boreale-dashboard/v")
            await page.wait_for_function(ready, arg="dashboard", timeout=60000)
            await asyncio.sleep(2.5)
            png = await page.screenshot(clip={"x": 0, "y": 56, "width": 400, "height": 300})
            save_ha(png, code, theme)
            await context.close()

    def save_ha(png: bytes, code: str, theme: str) -> None:
        from PIL import Image

        for language in (code, *(["fr-CA"] if code == "fr" else [])):  # Home Assistant has no Canadian French
            with Image.open(io.BytesIO(png)) as image:
                image.convert("RGB").resize(EVENING, Image.Resampling.LANCZOS).save(
                    OUT / boreale.folder(language) / f"evening-more-{theme}.webp", "WEBP", quality=84, method=6)

    ha.capture = capture
    sys.argv = ["capture_home_assistant.py", str(OUT), *(f"--language={one}" for one in only if one != "fr-CA")]
    ha.main()


def main() -> int:
    if len(sys.argv) >= 5 and sys.argv[1] == "console":
        consoles(*sys.argv[2:5], sys.argv[5:])
    elif len(sys.argv) >= 3 and sys.argv[1] == "phone":
        phone(sys.argv[2], sys.argv[3:])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
