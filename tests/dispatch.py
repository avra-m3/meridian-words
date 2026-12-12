"""Play the first two floors with Python Playwright and Chromium.

Serve the game over HTTP. Pass the server URL as the first argument.
"""

import re
import sys
import time
from playwright.sync_api import sync_playwright


def dispatch(page):
    def tap(label):
        button = page.get_by_role("button", name=re.compile("^" + label, re.I)).first
        deadline = time.monotonic() + 45
        while not button.is_visible() and time.monotonic() < deadline:
            page.keyboard.press("Space")
            page.wait_for_timeout(150)
        button.click(timeout=3000)

    def read_slip():
        return page.locator("#caption").inner_text().lower()

    audio = []
    page.on("request", lambda r: audio.append(r.url) if r.url.endswith(".mp3") else None)
    page.goto(sys.argv[1], wait_until="networkidle")
    page.locator("#floors button").first.click()
    page.get_by_role("button", name=re.compile("Thinking at the desk", re.I)).wait_for()
    assert not audio, audio
    tap("Hear the briefing")
    tap("Thinking at the desk")
    assert any(url.endswith("/intro.mp3") for url in audio)
    tap("Train a faster thinker")
    tap("Set the shelf yourself")
    dial = page.get_by_role("slider", name="Shelf position")
    for key in ("Home", "ArrowRight", "ArrowRight"):
        dial.press(key)
    tap("Send the word")
    page.get_by_role("button", name=re.compile("Under the labels", re.I)).wait_for()
    assert "halfway across: 2.1 s fetching, 0.6 s thinking" in read_slip()
    tap("Move the shelf to the desk")
    tap("Under the labels")
    tap("Take the lift to floor 2")
    tap("Send the van")
    tap("Price a stack")
    tap("Book one van")
    assert "van 11.6 s, fax 12.8 s" in read_slip()
    tap("Change the stack")
    page.get_by_role("slider", name="Stack").press("Home")
    tap("Fax each word")
    assert "van 7.4 s, fax 1.6 s" in read_slip()
    tap("Try the fax")
    tap("Under the labels")
    tap("Take the lift to floor 3")
    page.wait_for_function("document.querySelector('#brandFloor').textContent.includes('Musical Desks')")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        args = ["--use-angle=metal"] if sys.platform == "darwin" else []
        browser = playwright.chromium.launch(args=args)
        page = browser.new_page(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        dispatch(page)
        assert not errors, errors
        browser.close()
        print("Both dispatch floors passed.")
