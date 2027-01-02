import os

import pytest


# Uses the Microsoft Edge installed on this computer, so no browser download is needed.
# Set QUIZ_BROWSER_CHANNEL=chromium to use the browser Playwright downloads instead.
@pytest.fixture(scope="session")
def browser_channel():
    return os.environ.get("QUIZ_BROWSER_CHANNEL", "msedge")
