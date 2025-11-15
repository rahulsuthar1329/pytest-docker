import re
import pytest
from src.mediafire_login import login_mediafire


@pytest.mark.login
def test_mediafire_login_success(page, mediafire_credentials, artifacts_dir, logger):
    logger.info("start login")
    url = login_mediafire(
        page, mediafire_credentials["email"], mediafire_credentials["password"]
    )
    logger.info("login finished")
    page.on("console", lambda msg: logger.info(f"console {msg.type()}: {msg.text()}"))
    page.screenshot(path=str(artifacts_dir / "login_success.png"))
    assert re.search(r"(?:app\.)?mediafire\.com/(?:folder/)?(myfiles|account)", url)


@pytest.mark.login
def test_mediafire_login_wrong_password_stays_on_login(page, mediafire_credentials, artifacts_dir, logger):
    logger.info("start wrong password test")
    page.goto("https://www.mediafire.com/login/")
    page.wait_for_load_state("domcontentloaded")
    page.locator("xpath=//*[@id='widget_login_email']").first.fill(mediafire_credentials["email"])
    wrong = mediafire_credentials["password"] + "ZZ"
    page.locator("xpath=//*[@id='widget_login_pass']").first.fill(wrong)
    page.locator("xpath=/html[1]/body[1]/div[1]/div[1]/div[2]/div[1]/div[1]/div[2]/form[1]/button[1]").first.click()
    page.wait_for_load_state("networkidle")
    page.screenshot(path=str(artifacts_dir / "login_failed.png"))
    logger.info("wrong password finished")
    assert not re.search(r"(?:app\.)?mediafire\.com/(?:folder/)?(myfiles|account)", page.url)
