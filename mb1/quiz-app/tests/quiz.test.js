// Tests for the quiz rules. Run with: npm test (or: node --test tests/)
const { test, describe } = require("node:test");
const assert = require("node:assert/strict");

const {
  SECONDS_PER_QUESTION, shuffle, makeQuiz, isFinished, isComplete,
  recordAnswer, goToNext, getScore, secondsLeft
} = require("../quiz.js");
const { QUESTIONS } = require("../questions.js");

// Runs a quiz to the end, answering each question with `pick(index)`.
function playAll(quiz, pick) {
  for (let i = 0; i < quiz.questions.length; i++) {
    recordAnswer(quiz, pick(i));
    goToNext(quiz);
  }
  return quiz;
}

describe("questions (automatic checks)", () => {
  test("there are 10 questions", () => {
    assert.equal(QUESTIONS.length, 10);
  });

  test("every question has text, 4 different options and exactly 1 correct answer", () => {
    for (const q of QUESTIONS) {
      assert.ok(q.text.trim().length > 0, `empty text: ${JSON.stringify(q)}`);
      assert.equal(q.options.length, 4, `not 4 options: ${q.text}`);
      assert.equal(new Set(q.options).size, 4, `duplicate options: ${q.text}`);
      assert.ok(Number.isInteger(q.correct) && q.correct >= 0 && q.correct <= 3, `bad correct index: ${q.text}`);
    }
  });
});

describe("R1 and R9: starting a quiz", () => {
  test("a new quiz starts at question 1 with no answers and score 0", () => {
    const quiz = makeQuiz(QUESTIONS);
    assert.equal(quiz.index, 0);
    assert.equal(quiz.answers.length, 0);
    assert.equal(quiz.questions.length, 10);
    assert.equal(getScore(quiz), 0);
  });

  test("Play again (R9) starts at question 1 with score 0", () => {
    const first = makeQuiz(QUESTIONS);
    playAll(first, (i) => first.questions[i].correct);
    assert.equal(getScore(first), 10);
    const second = makeQuiz(QUESTIONS, first);
    assert.equal(second.index, 0);
    assert.equal(getScore(second), 0);
  });
});

describe("R2: order is random but never the same as the last quiz", () => {
  test("each quiz has 10 different questions", () => {
    const quiz = makeQuiz(QUESTIONS);
    assert.equal(new Set(quiz.questions).size, 10);
    for (const q of QUESTIONS) assert.ok(quiz.questions.includes(q));
  });

  test("the order differs from the previous quiz, repeated 100 times", () => {
    let previous = makeQuiz(QUESTIONS);
    for (let run = 0; run < 100; run++) {
      const next = makeQuiz(QUESTIONS, previous);
      const same = next.questions.every((q, i) => q === previous.questions[i]);
      assert.equal(same, false, `run ${run} repeated the previous order`);
      previous = next;
    }
  });

  test("shuffle does not change the list it is given", () => {
    const list = [1, 2, 3, 4, 5];
    const copy = shuffle(list);
    assert.deepEqual(list, [1, 2, 3, 4, 5]);
    assert.deepEqual([...copy].sort(), [1, 2, 3, 4, 5]);
  });
});

describe("R3 and R4: answering locks the question", () => {
  test("an answer is saved, and the question is then finished", () => {
    const quiz = makeQuiz(QUESTIONS);
    assert.equal(isFinished(quiz), false);
    assert.equal(recordAnswer(quiz, 0), true);
    assert.equal(isFinished(quiz), true);
    assert.deepEqual(quiz.answers, [0]);
  });

  test("clicking another option after answering changes nothing (R4, E2)", () => {
    const quiz = makeQuiz(QUESTIONS);
    recordAnswer(quiz, 2);
    assert.equal(recordAnswer(quiz, 3), false);
    assert.equal(recordAnswer(quiz, 0), false);
    assert.deepEqual(quiz.answers, [2]);
  });

  test("a timeout after an answer changes nothing (E3)", () => {
    const quiz = makeQuiz(QUESTIONS);
    recordAnswer(quiz, 1);
    assert.equal(recordAnswer(quiz, null), false);
    assert.deepEqual(quiz.answers, [1]);
  });

  test("an option number outside 0 to 3 is rejected", () => {
    const quiz = makeQuiz(QUESTIONS);
    assert.equal(recordAnswer(quiz, 4), false);
    assert.equal(recordAnswer(quiz, -1), false);
    assert.equal(recordAnswer(quiz, "0"), false);
    assert.equal(isFinished(quiz), false);
  });
});

describe("R5: timing out counts as wrong, with no point", () => {
  test("a null answer finishes the question and scores nothing", () => {
    const quiz = makeQuiz(QUESTIONS);
    assert.equal(recordAnswer(quiz, null), true);
    assert.equal(isFinished(quiz), true);
    assert.equal(getScore(quiz), 0);
  });

  test("the timer starts at 20 seconds", () => {
    const now = 1_000_000;
    assert.equal(SECONDS_PER_QUESTION, 20);
    assert.equal(secondsLeft(now + 20_000, now), 20);
  });

  test("secondsLeft counts down in whole seconds and never goes below 0", () => {
    const deadline = 20_000;
    assert.equal(secondsLeft(deadline, 0), 20);
    assert.equal(secondsLeft(deadline, 10_500), 10);
    assert.equal(secondsLeft(deadline, 20_000), 0);
    assert.equal(secondsLeft(deadline, 35_000), 0);
  });
});

describe("R6 and R7: Next", () => {
  test("Next is blocked before the question is finished", () => {
    const quiz = makeQuiz(QUESTIONS);
    assert.equal(goToNext(quiz), false);
    assert.equal(quiz.index, 0);
  });

  test("after answering, Next moves to question 2 with nothing chosen", () => {
    const quiz = makeQuiz(QUESTIONS);
    recordAnswer(quiz, 0);
    assert.equal(goToNext(quiz), true);
    assert.equal(quiz.index, 1);
    assert.equal(isFinished(quiz), false);
  });

  test("after a timeout, Next also moves on", () => {
    const quiz = makeQuiz(QUESTIONS);
    recordAnswer(quiz, null);
    assert.equal(goToNext(quiz), true);
    assert.equal(quiz.index, 1);
  });

  test("Next does nothing again on the same question (E1)", () => {
    const quiz = makeQuiz(QUESTIONS);
    recordAnswer(quiz, 0);
    goToNext(quiz);
    assert.equal(goToNext(quiz), false);
    assert.equal(quiz.index, 1);
  });

  test("Next does not move past the last question", () => {
    const quiz = makeQuiz(QUESTIONS);
    playAll(quiz, () => null);
    assert.equal(quiz.index, 9);
    assert.equal(goToNext(quiz), false);
    assert.equal(quiz.index, 9);
  });
});

describe("R8: finishing and scoring", () => {
  test("7 right, 2 wrong and 1 timeout scores 7 out of 10", () => {
    const quiz = makeQuiz(QUESTIONS);
    playAll(quiz, (i) => {
      const correct = quiz.questions[i].correct;
      if (i < 7) return correct;
      if (i < 9) return (correct + 1) % 4;
      return null;
    });
    assert.equal(isComplete(quiz), true);
    assert.equal(quiz.answers.length, 10);
    assert.equal(getScore(quiz), 7);
  });

  test("answering everything correctly scores 10", () => {
    const quiz = makeQuiz(QUESTIONS);
    playAll(quiz, (i) => quiz.questions[i].correct);
    assert.equal(getScore(quiz), 10);
  });

  test("a quiz is not complete until all 10 questions are answered", () => {
    const quiz = makeQuiz(QUESTIONS);
    recordAnswer(quiz, 0);
    goToNext(quiz);
    assert.equal(isComplete(quiz), false);
  });
});
