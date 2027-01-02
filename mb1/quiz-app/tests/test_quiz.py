"""Answering, the timer, the score and the review, in the real page (design: test_quiz.py)."""
import re

from playwright.sync_api import expect

from helpers import (
    SECONDS_MS, answer, correct_index, next_question, open_quiz, play,
    seven_right_two_wrong_one_timeout, settle, start,
)


def test_start_shows_question_one_with_four_options_and_20_seconds(page):
    open_quiz(page)
    start(page)
    expect(page.locator("#progress")).to_have_text("Question 1 of 10")
    expect(page.locator("#options button")).to_have_count(4)
    expect(page.locator("#timer")).to_have_text("20s")


def test_hundred_new_quizzes_have_10_questions_in_a_new_order_each_time(page):
    open_quiz(page)
    ok = page.evaluate("""() => {
        let prev = makeQuiz(QUESTIONS);
        for (let run = 0; run < 100; run++) {
            const next = makeQuiz(QUESTIONS, prev);
            if (new Set(next.questions).size !== 10) return 'repeat in a quiz';
            if (next.questions.every((q, i) => q === prev.questions[i])) return 'same order at run ' + run;
            prev = next;
        }
        return 'ok';
    }""")
    assert ok == "ok"


def test_right_answer_shows_correct_and_stops_the_timer(page):
    open_quiz(page)
    start(page)
    answer(page, correct_index(page))
    expect(page.locator("#feedback")).to_have_text("Correct")
    before = page.locator("#timer").text_content()
    page.clock.run_for(3_000)
    assert page.locator("#timer").text_content() == before


def test_wrong_answer_shows_wrong_and_marks_the_right_option(page):
    open_quiz(page)
    start(page)
    correct = correct_index(page)
    wrong = (correct + 1) % 4
    answer(page, wrong)
    expect(page.locator("#feedback")).to_have_text("Wrong")
    expect(page.locator(f'#options button[data-choice="{wrong}"]')).to_have_class(re.compile("wrong"))
    expect(page.locator(f'#options button[data-choice="{correct}"]')).to_have_class(re.compile("correct"))


def test_other_options_do_nothing_after_an_answer(page):
    open_quiz(page)
    start(page)
    correct = correct_index(page)
    answer(page, correct)
    for other in range(4):
        if other != correct:
            page.locator(f'#options button[data-choice="{other}"]').click(force=True)
    expect(page.locator("#feedback")).to_have_text("Correct")
    assert page.evaluate("quiz.answers") == [correct]


def test_quick_second_click_does_not_count(page):
    open_quiz(page)
    start(page)
    first = (correct_index(page) + 1) % 4
    answer(page, first)
    page.locator('#options button[data-choice="0"]').click(force=True)
    assert page.evaluate("quiz.answers") == [first]


def test_no_answer_for_20_seconds_is_timed_out_with_no_point(page):
    open_quiz(page)
    start(page)
    page.clock.run_for(SECONDS_MS)
    expect(page.locator("#feedback")).to_have_text("Time's up")
    expect(page.locator("#options button").first).to_be_disabled()
    expect(page.locator("#next-button")).to_be_enabled()
    assert page.evaluate("getScore(quiz)") == 0


def test_answer_just_before_the_time_runs_out_still_counts(page):
    open_quiz(page)
    start(page)
    page.clock.run_for(SECONDS_MS - 1_000)  # one second left
    answer(page, correct_index(page))
    expect(page.locator("#feedback")).to_have_text("Correct")


def test_click_just_after_the_time_runs_out_does_not_count(page):
    open_quiz(page)
    start(page)
    page.clock.run_for(SECONDS_MS)
    page.locator('#options button[data-choice="0"]').click(force=True)
    assert page.evaluate("quiz.answers") == [None]


def test_next_is_disabled_on_a_new_question(page):
    open_quiz(page)
    start(page)
    expect(page.locator("#next-button")).to_be_disabled()


def test_next_after_an_answer_shows_question_two_with_nothing_chosen(page):
    open_quiz(page)
    start(page)
    answer(page, correct_index(page))
    next_question(page)
    expect(page.locator("#progress")).to_have_text("Question 2 of 10")
    expect(page.locator("#timer")).to_have_text("20s")
    expect(page.locator("#options .correct, #options .wrong")).to_have_count(0)
    expect(page.locator("#next-button")).to_be_disabled()


def test_seven_right_two_wrong_one_timeout_gives_7_out_of_10_and_a_review(page):
    open_quiz(page)
    start(page)
    play(page, seven_right_two_wrong_one_timeout)
    expect(page.locator("#score-text")).to_have_text("You scored 7 out of 10")
    expect(page.locator("#review li")).to_have_count(10)
    expect(page.locator("#review")).to_contain_text("No answer")
    assert page.locator("#review li", has_text="No answer").count() == 1


def test_play_again_starts_at_question_one_with_score_zero(page):
    open_quiz(page)
    start(page)
    play(page, seven_right_two_wrong_one_timeout)
    page.click("#again-button")
    settle(page)
    expect(page.locator("#progress")).to_have_text("Question 1 of 10")
    assert page.evaluate("getScore(quiz)") == 0


def test_double_click_on_start_shows_question_one_once(page):
    open_quiz(page)
    page.dblclick("#start-button", force=True)
    settle(page)
    expect(page.locator("#progress")).to_have_text("Question 1 of 10")
    assert page.evaluate("quiz.index") == 0


def test_double_click_on_next_does_not_skip_a_question(page):
    open_quiz(page)
    start(page)
    answer(page, correct_index(page))
    page.dblclick("#next-button", force=True)
    settle(page)
    expect(page.locator("#progress")).to_have_text("Question 2 of 10")
    assert page.evaluate("quiz.index") == 1


def test_html_in_a_question_is_shown_as_plain_text(page):
    open_quiz(page)
    start(page)
    page.evaluate("quiz.questions[quiz.index].text = '<b>bold</b> & <p>x</p>'; showQuestion()")
    settle(page)
    expect(page.locator("#question-text")).to_have_text("<b>bold</b> & <p>x</p>")
    assert page.locator("#question-text b, #question-text p").count() == 0


def test_html_in_an_option_is_shown_as_plain_text(page):
    open_quiz(page)
    start(page)
    page.evaluate("quiz.questions[quiz.index].options[0] = '<p>'; showQuestion()")
    settle(page)
    expect(page.locator('#options button[data-choice="0"]')).to_have_text("<p>")
    assert page.locator("#options p").count() == 0


def test_keyboard_only_can_start_and_answer(page):
    open_quiz(page)
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    settle(page)
    expect(page.locator("#progress")).to_have_text("Question 1 of 10")
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    expect(page.locator("#feedback")).not_to_have_text("")
