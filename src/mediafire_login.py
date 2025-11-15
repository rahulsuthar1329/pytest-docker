import re
from playwright.sync_api import Page, expect


def login_mediafire(page: Page, email: str, password: str) -> str:
    page.goto("https://www.mediafire.com/login/")
    page.wait_for_load_state("domcontentloaded")

    try:
        page.locator("xpath=//*[normalize-space()='I Accept']").first.click(timeout=2000)
    except Exception:
        pass

    _fill_first_match(
        page,
        [
            "xpath=//*[@id='widget_login_email']",
            "xpath=//*[@name='login_email']",
            "xpath=//input[@type='email']",
            "xpath=//input[contains(@placeholder,'Email')]",
        ],
        email,
    )
    _fill_first_match(
        page,
        [
            "xpath=//*[@id='widget_login_pass']",
            "xpath=//*[@name='login_pass']",
            "xpath=//input[@type='password']",
            "xpath=//input[contains(@placeholder,'Password')]",
        ],
        password,
    )

    clicked = _click_first_match(
        page,
        [
            "xpath=/html[1]/body[1]/div[1]/div[1]/div[2]/div[1]/div[1]/div[2]/form[1]/button[1]",
            "xpath=//button[normalize-space()='Log in' or normalize-space()='Sign in']",
            "xpath=//button[@type='submit']",
            "xpath=//*[@id='login_submit']",
        ],
    )
    if not clicked:
        try:
            page.keyboard.press("Enter")
        except Exception:
            pass

    page.wait_for_load_state("networkidle")
    expect(page).not_to_have_url(re.compile(r"/login(\?|$)"), timeout=15000)
    expect(page).to_have_url(
        re.compile(r"(?:app\.)?mediafire\.com/(?:folder/)?(myfiles|account)"), timeout=20000
    )
    return page.url


def _fill_first_match(page: Page, selectors: list[str], value: str) -> bool:
    for sel in selectors:
        locator = page.locator(sel)
        try:
            if locator.count():
                locator.first.fill(value, timeout=5000)
                return True
            locator.first.fill(value, timeout=1500)
            return True
        except Exception:
            continue
    try:
        page.locator("xpath=//input").first.fill(value)
        return True
    except Exception:
        return False


def _click_first_match(page: Page, selectors: list[str]) -> bool:
    for sel in selectors:
        locator = page.locator(sel)
        try:
            if locator.count():
                locator.first.click(timeout=5000)
                return True
            locator.first.click(timeout=1500)
            return True
        except Exception:
            continue
    return False
