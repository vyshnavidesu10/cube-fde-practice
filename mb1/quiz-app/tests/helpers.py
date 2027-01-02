"""Shared helpers for the browser tests. Each test opens the real index.html and plays it like a player."""
from pathlib import Path

INDEX = (Path(__file__).resolve().parent.parent / "index.html").as_uri()

# The page ignores clicks for 300 ms after a screen changes (E1). The pretend clock moves past that.
SETTLE_MS = 500
SECONDS_MS = 20_000


def open_quiz(page):
    """Opens the quiz with a pretend clock, so the 20-second timer can be skipped."""
    page.clock.install()
    page.goto(INDEX)
    page.clock.run_for(SETTLE_MS)  # the start screen also ignores clicks for a moment after it appears
    return page


def settle(page):
    page.clock.run_for(SETTLE_MS)


def start(page):
    page.click("#start-button")
    settle(page)


def correct_index(page):
    return page.evaluate("quiz.questions[quiz.index].correct")


def answer(page, choice):
    page.click(f'#options button[data-choice="{choice}"]')


def next_question(page):
    page.click("#next-button")
    settle(page)


def play(page, plan):
    """Plays all 10 questions. plan(i, correct) returns the option to pick, or None to let the time run out."""
    for i in range(10):
        choice = plan(i, correct_index(page))
        if choice is None:
            page.clock.run_for(SECONDS_MS)
        else:
            answer(page, choice)
        next_question(page)


def seven_right_two_wrong_one_timeout(i, correct):
    if i < 7:
        return correct
    if i < 9:
        return (correct + 1) % 4
    return None


def set_best(page, value):
    """Puts a saved best score in localStorage, as if an earlier visit had saved it."""
    page.evaluate(f"localStorage.setItem('timed-quiz-best', {value!r})")
