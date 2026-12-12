import importlib.util
import sys
from pathlib import Path

import pytest
from litestar.testing import TestClient


def _load_app() -> TestClient:
    # Load `app.py` under a unique module name. The fastapi-app folder also has
    # an `app.py`, and pytest runs both folders in one process.
    path = Path(__file__).with_name("app.py")
    spec = importlib.util.spec_from_file_location("litestar_app_module", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return TestClient(module.app)


@pytest.fixture(scope="session")
def client():
    with _load_app() as client:
        yield client
