import os
import re
import time
import logging
import uuid
from pathlib import Path
import pytest
from dotenv import load_dotenv
load_dotenv()

ARTIFACTS_DIR = os.getenv("ARTIFACTS_DIR", "artifacts")
Path(ARTIFACTS_DIR).mkdir(parents=True, exist_ok=True)


@pytest.fixture(scope="session")
def mediafire_credentials():
    email = os.getenv("MEDIAFIRE_EMAIL")
    password = os.getenv("MEDIAFIRE_PASSWORD")
    if not email or not password:
        pytest.skip(
            "MEDIAFIRE_EMAIL and MEDIAFIRE_PASSWORD must be set in .env or environment"
        )
    return {"email": email, "password": password}


def _env_true(v: str | None) -> bool:
    return str(v).lower() in {"1", "true", "yes", "on"}


def pytest_configure(config: pytest.Config):
    in_docker = Path("/.dockerenv").exists() or _env_true(os.getenv("RUNNING_IN_DOCKER"))
    headed_env = os.getenv("PLAYWRIGHT_HEADED") or os.getenv("HEADED")
    headless_env = os.getenv("PLAYWRIGHT_HEADLESS") or os.getenv("HEADLESS")
    if headed_env is not None:
        if _env_true(headed_env):
            try:
                config.option.headed = True
            except Exception:
                pass
        else:
            try:
                config.option.headed = False
            except Exception:
                pass
    elif headless_env is not None:
        if _env_true(headless_env):
            try:
                config.option.headed = False
            except Exception:
                pass
        else:
            try:
                config.option.headed = True
            except Exception:
                pass
    else:
        if not in_docker:
            try:
                config.option.headed = True
            except Exception:
                pass


@pytest.fixture(scope="function")
def artifacts_dir(request):
    ts = time.strftime("%Y%m%d-%H%M%S")
    name = re.sub(r"[^a-zA-Z0-9_.-]+", "_", request.node.name)
    p = Path(ARTIFACTS_DIR) / f"{name}_{ts}"
    p.mkdir(parents=True, exist_ok=True)
    return p


@pytest.fixture(scope="function")
def logger(artifacts_dir):
    lg = logging.getLogger(f"test.{uuid.uuid4()}")
    lg.setLevel(logging.INFO)
    fh = logging.FileHandler(artifacts_dir / "test.log")
    fh.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    fh.setFormatter(fmt)
    lg.addHandler(fh)
    try:
        yield lg
    finally:
        lg.removeHandler(fh)
        fh.close()


@pytest.fixture(autouse=True)
def tracing(request, artifacts_dir):
    if "page" not in request.fixturenames:
        yield
        return
    page = request.getfixturevalue("page")
    page.context.tracing.start(screenshots=True, snapshots=True, sources=False)
    try:
        yield
    finally:
        page.context.tracing.stop(path=str(Path(artifacts_dir) / "trace.zip"))
