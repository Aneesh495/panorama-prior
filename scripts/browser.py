"""Run the local atlas in an isolated Chromium profile, with no external requests."""

import argparse
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

from panorama.records import require
from panorama.storage import digest, load, save


@contextmanager
def local():
    proc = subprocess.Popen(
        [sys.executable, "-m", "panorama", "serve", "--port", "0"],
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        url = proc.stdout.readline().strip()
        require(url.startswith("http://127.0.0.1:"), "atlas failed to start")
        yield url
    finally:
        proc.terminate()
        proc.wait(timeout=10)


def exercise(out):
    out.mkdir(parents=True, exist_ok=False)
    with local() as url, sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000}, accept_downloads=True)
        page.set_default_timeout(12000)
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.on("response", lambda res: errors.append(res.url) if res.status >= 400 else None)
        page.route(
            "**/*",
            lambda route: (
                route.continue_()
                if urlsplit(route.request.url).netloc == urlsplit(url).netloc
                else route.abort()
            ),
        )
        page.goto(url)
        page.wait_for_selector("#ranks button")
        page.wait_for_function("document.querySelector('#street').naturalWidth>0")
        page.screenshot(path=out / "challenge.png", full_page=True)
        photo = page.locator("#street").get_attribute("src")
        image = page.request.get(url.rstrip("/") + photo).body()
        for index in range(4):
            page.locator("#map").click(position={"x": 310, "y": 210})
            if index == 3:
                page.get_by_text("Add second view").click()
                page.wait_for_selector("#views button:nth-child(2)[aria-pressed=true]")
                require(page.locator("#lat").input_value() != "", "pin reset")
                page.wait_for_function("document.querySelector('#street').naturalWidth>0")
                page.screenshot(path=out / "pair.png", full_page=True)
                page.locator("#lat").fill("51")
                page.locator("#lon").fill("3")
            page.locator("#submit").click()
            page.wait_for_selector("#result:visible")
            if index < 3:
                page.locator("#next").click()
                page.wait_for_selector("#coords:visible")
        page.screenshot(path=out / "result.png", full_page=True)
        with page.expect_download() as info:
            page.locator("#save").click()
        info.value.save_as(out / "replay.json")
        page.reload()
        page.locator("#history").click()
        page.locator("#log button").first.click()
        page.wait_for_selector("#result:visible")
        page.locator("#upload").click()
        page.locator("#files").set_input_files(
            [{"name": "manual.jpg", "mimeType": "image/jpeg", "buffer": image}]
        )
        page.wait_for_selector("#board:visible")
        require(page.locator("#title").inner_text() == "Image estimate", "manual route failed")
        page.locator("#play").click()
        page.wait_for_selector("#coords:visible")
        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_timeout(300)
        page.screenshot(path=out / "mobile.png", full_page=True)
        require(
            page.evaluate("document.documentElement.scrollWidth<=innerWidth"), "mobile overflow"
        )
        require(not errors, str(errors))
        record = load(out / "replay.json")
        require(
            record["guess"] == {"lat": 51, "lon": 3} and len(record["scene"]["pixels"]) == 2,
            "unexpected round",
        )
        save(
            out / "browser.json",
            {
                "engine": browser.version,
                "screens": {p.name: digest(p) for p in out.glob("*.png")},
                "replay": digest(out / "replay.json"),
            },
        )
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    exercise(parser.parse_args().out)
