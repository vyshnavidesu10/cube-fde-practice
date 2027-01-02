// The rules of the quiz. This file never touches the page or localStorage.

// The time limit for each question (R5). Change it here.
const SECONDS_PER_QUESTION = 20;

// Returns a shuffled copy of a list. The original list is not changed (R2).
function shuffle(list) {
  const copy = list.slice();
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

// Makes a new quiz: 10 questions in a random order. The order is never the
// same as the previous quiz's order (R1, R2, R9).
function makeQuiz(questions, previous) {
  const previousOrder = previous ? previous.questions : null;
  let order = shuffle(questions);
  if (previousOrder && questions.length > 1) {
    while (order.every((q, i) => q === previousOrder[i])) {
      order = shuffle(questions);
    }
  }
  return { questions: order, index: 0, answers: [] };
}

// True when the current question has an answer or has timed out (R4, R6).
function isFinished(quiz) {
  return quiz.answers.length > quiz.index;
}

// True when every question has been finished.
function isComplete(quiz) {
  return quiz.answers.length === quiz.questions.length;
}

// Saves the choice for the current question. `null` means no answer (time ran out).
// Does nothing if the question is already finished (R3, R4, R5, E2, E3).
// Returns true if the answer was saved.
function recordAnswer(quiz, choice) {
  if (isFinished(quiz)) return false;
  if (choice !== null && !(Number.isInteger(choice) && choice >= 0 && choice <= 3)) {
    return false;
  }
  quiz.answers.push(choice);
  return true;
}

// Moves to the next question, only if the current one is finished (R6, R7, E1).
// Returns true if it moved.
function goToNext(quiz) {
  if (!isFinished(quiz)) return false;
  if (quiz.index >= quiz.questions.length - 1) return false;
  quiz.index++;
  return true;
}

// Counts the correct answers. Timed-out questions score nothing (R8).
function getScore(quiz) {
  let score = 0;
  quiz.answers.forEach((choice, i) => {
    if (choice !== null && choice === quiz.questions[i].correct) score++;
  });
  return score;
}

// Whole seconds left until the deadline, never below 0 (R5, E4).
function secondsLeft(deadline, now) {
  return Math.max(0, Math.ceil((deadline - now) / 1000));
}

// Lets the tests load these functions. Browsers have no `module`, so this does nothing there.
if (typeof module !== "undefined") {
  module.exports = { SECONDS_PER_QUESTION, shuffle, makeQuiz, isFinished, isComplete, recordAnswer, goToNext, getScore, secondsLeft };
}
