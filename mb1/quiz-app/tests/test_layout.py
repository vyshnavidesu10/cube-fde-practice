"""Small screens and long text (design: test_layout.py)."""
import pytest
from playwright.sync_api import expect

from helpers import (
    SECONDS_MS, correct_index, open_quiz, play, seven_right_two_wrong_one_timeout, settle, start,
)

NO_SIDEWAYS_SCROLL = """() => {
    const root = document.documentElement;
    return root.scrollWidth <= root.clientWidth;
}"""


@pytest.mark.parametrize("width", [320, 390])
def test_every_screen_fits_without_sideways_scrolling(page, width):
    page.set_viewport_size({"width": width, "height": 800})
    open_quiz(page)
    assert page.evaluate(NO_SIDEWAYS_SCROLL), "start screen scrolls sideways"

    start(page)
    assert page.evaluate(NO_SIDEWAYS_SCROLL), "question screen scrolls sideways"

    play(page, seven_right_two_wrong_one_timeout)
    expect(page.locator("#result-screen")).to_be_visible()
    assert page.evaluate(NO_SIDEWAYS_SCROLL), "result screen scrolls sideways"


def test_long_question_and_option_wrap_at_320_pixels(page):
    page.set_viewport_size({"width": 320, "height": 800})
    open_quiz(page)
    start(page)
    long_question = "Word " * 60  # about 300 characters
    long_option = "x" * 100
    page.evaluate(
        "([q, o]) => { quiz.questions[quiz.index].text = q; quiz.questions[quiz.index].options[0] = o; showQuestion(); }",
        [long_question.strip(), long_option],
    )
    settle(page)
    assert page.evaluate(NO_SIDEWAYS_SCROLL), "long text pushes the page sideways"
    expect(page.locator("#question-text")).to_be_visible()
    expect(page.locator('#options button[data-choice="0"]')).to_be_visible()
