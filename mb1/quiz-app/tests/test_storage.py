"""The best score, kept after a reload (design: test_storage.py)."""
from playwright.sync_api import expect

from helpers import (
    SECONDS_MS, answer, correct_index, next_question, open_quiz, play, set_best, settle, start,
    seven_right_two_wrong_one_timeout,
)


def score_seven(page):
    start(page)
    play(page, seven_right_two_wrong_one_timeout)


def test_new_best_shows_its_message_and_survives_a_reload(page):
    open_quiz(page)
    score_seven(page)
    expect(page.locator("#new-best")).to_have_text("New best score!")
    page.reload()
    settle(page)
    expect(page.locator("#start-best")).to_have_text("Best: 7 out of 10")


def test_reloading_in_the_middle_shows_start_and_keeps_the_best(page):
    open_quiz(page)
    set_best(page, 6)
    page.reload()
    settle(page)
    start(page)
    for _ in range(4):
        answer(page, correct_index(page))
        page.click("#next-button")
        settle(page)
    expect(page.locator("#progress")).to_have_text("Question 5 of 10")
    page.reload()
    settle(page)
    expect(page.locator("#start-screen")).to_be_visible()
    expect(page.locator("#start-best")).to_have_text("Best: 6 out of 10")


def test_first_visit_shows_none_yet(page):
    open_quiz(page)
    expect(page.locator("#start-best")).to_have_text("Best: none yet")


def test_damaged_saved_scores_count_as_none_and_the_quiz_still_works(page):
    open_quiz(page)
    for bad in ["abc", "-5", "99"]:
        set_best(page, bad)
        page.reload()
        settle(page)
        expect(page.locator("#start-best")).to_have_text("Best: none yet")
        score_seven(page)
        expect(page.locator("#score-text")).to_have_text("You scored 7 out of 10")
        page.evaluate("localStorage.removeItem('timed-quiz-best')")
        page.reload()
        settle(page)


def test_blocked_storage_still_keeps_the_best_until_reload(page):
    page.add_init_script(
        "Object.defineProperty(window, 'localStorage', {get() { throw new Error('blocked'); }});"
    )
    open_quiz(page)
    score_seven(page)
    expect(page.locator("#result-best")).to_have_text("Best: 7 out of 10")
    page.click("#again-button")
    settle(page)
    play(page, lambda i, correct: None)  # a second quiz, every question timed out
    expect(page.locator("#result-best")).to_have_text("Best: 7 out of 10")


def test_same_score_as_best_does_not_change_it_or_show_the_message(page):
    open_quiz(page)
    set_best(page, 7)
    page.reload()
    settle(page)
    score_seven(page)
    expect(page.locator("#result-best")).to_have_text("Best: 7 out of 10")
    expect(page.locator("#new-best")).to_have_text("")


def test_lower_score_than_best_does_not_change_it(page):
    open_quiz(page)
    set_best(page, 7)
    page.reload()
    settle(page)
    start(page)
    play_five(page)
    expect(page.locator("#result-best")).to_have_text("Best: 7 out of 10")
    expect(page.locator("#new-best")).to_have_text("")


def test_first_score_of_zero_is_saved_with_no_message(page):
    open_quiz(page)
    start(page)
    play(page, lambda i, correct: None)
    expect(page.locator("#score-text")).to_have_text("You scored 0 out of 10")
    expect(page.locator("#result-best")).to_have_text("Best: 0 out of 10")
    expect(page.locator("#new-best")).to_have_text("")


def play_five(page):
    for i in range(10):
        correct = correct_index(page)
        if i < 5:
            answer(page, correct)
        else:
            page.clock.run_for(SECONDS_MS)
        next_question(page)
