"""Play through all three floor 4 timecards. Serve the repository over HTTP first.

Run with `python3 tests/clock-out.py http://localhost:8000/`. Requires Playwright for
Python and its Chromium browser (`playwright install chromium`).
"""

import sys
import time

from playwright.sync_api import sync_playwright


def clock_out(page, base, method):
    page.goto(base, wait_until="networkidle")
    page.get_by_role("button", name="The Briefing", exact=False).click()
    used_pad = False
    end = time.monotonic() + 120
    choices = page.locator("#choices button")
    while not choices.count():
        assert time.monotonic() < end, page.locator(".hud").inner_text()
        page.keyboard.press("Space")
        if page.locator("#tags4.live").count():
            has_hand_sample = page.locator("#history .row").count() > 0
            if not used_pad and (method == "list" or method == "both" and has_hand_sample):
                page.keyboard.press("p")
                used_pad = True
            page.keyboard.press("f")
            page.keyboard.press("Enter")
        page.wait_for_timeout(150)

    rows = page.locator("#history .row")
    times = {row.locator("span").inner_text(): row.locator("b").inner_text() for row in rows.all()}
    assert ("By hand" in times) == (method != "list"), times
    assert ("With the list" in times) == (method != "hand"), times
    if method == "hand":
        page.get_by_role("button", name="Clock out", exact=False).click()
    else:
        choices.first.click()
        exit_button = page.get_by_role("button", name="Clock out at reception")
        end = time.monotonic() + 40
        while not exit_button.is_visible():
            assert time.monotonic() < end, "Missing exit on the reveal panel"
            page.keyboard.press("Space")
            page.wait_for_timeout(150)
        exit_button.click()
    page.get_by_role("heading", name="Clocked out").wait_for()
    report = page.locator("#start p").inner_text()
    for label in ("By hand", "With the list"):
        assert f"{label}: {times.get(label, 'no timed word')}" in report, report

    page.get_by_role("button", name="The Annex", exact=False).focus()
    page.keyboard.press("Enter")
    page.wait_for_function("document.querySelector('#brandFloor').textContent.includes('Annex')")
    print(f"{method}: {report}", flush=True)


if __name__ == "__main__":
    with sync_playwright() as playwright:
        gpu = ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"] if sys.platform == "darwin" else []
        browser = playwright.chromium.launch(args=gpu)
        for method in ("both", "hand", "list"):
            page = browser.new_page(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            clock_out(page, sys.argv[1], method)
            assert not errors, errors
            page.close()
        browser.close()
