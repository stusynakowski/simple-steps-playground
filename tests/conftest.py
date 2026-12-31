import pytest

import check


@pytest.fixture(scope="session")
def app():
    """The app serving core's examples, asked over HTTP as the browser asks it."""
    with check.serving(check.ROOT / "core_examples" / "serve.py") as browser:
        yield browser
