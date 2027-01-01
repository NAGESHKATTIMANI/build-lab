"""Test fixtures that avoid the restricted system temporary directory."""

from pathlib import Path
import shutil

import pytest


@pytest.fixture
def tmp_path(request: pytest.FixtureRequest) -> Path:
    path = Path(".pytest_tmp") / request.node.name
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)
    return path
