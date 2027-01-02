// Connects the rules (quiz.js) and the saved score (storage.js) to the page.

const startScreen = document.getElementById("start-screen");
const questionScreen = document.getElementById("question-screen");
const resultScreen = document.getElementById("result-screen");

const startBest = document.getElementById("start-best");
const startButton = document.getElementById("start-button");
const progressText = document.getElementById("progress");
const timerText = document.getElementById("timer");
const questionText = document.getElementById("question-text");
const optionsBox = document.getElementById("options");
const feedbackText = document.getElementById("feedback");
const nextButton = document.getElementById("next-button");
const scoreText = document.getElementById("score-text");
const resultBest = document.getElementById("result-best");
const newBestText = document.getElementById("new-best");
const reviewList = document.getElementById("review");
const againButton = document.getElementById("again-button");

let quiz = null;
let best = loadBest();
let deadline = 0;      // the time this question ends (E4: uses the clock, not counted ticks)
let timer = null;      // the running timer, so it can be stopped
let lockUntil = 0;     // clicks are ignored until this time, so a double-click counts once (E1)

const LOCK_MS = 300;

function lockClicks() {
  lockUntil = Date.now() + LOCK_MS;
}

// Wraps a click handler so it ignores clicks made during the short lock after a screen change (E1).
function guard(handler) {
  return () => {
    if (Date.now() < lockUntil) return;
    handler();
  };
}

function bestText(score) {
  return score === null ? "none yet" : `${score} out of 10`;
}

// Shows one screen and hides the others (R1, R8).
function showScreen(screen) {
  startScreen.hidden = screen !== "start";
  questionScreen.hidden = screen !== "question";
  resultScreen.hidden = screen !== "result";
  lockClicks();
}

function updateTimer() {
  timerText.textContent = `${secondsLeft(deadline, Date.now())}s`;
}

// Runs a few times a second. When the time is up, the question counts as unanswered (R5).
function tick() {
  updateTimer();
  if (secondsLeft(deadline, Date.now()) === 0 && !isFinished(quiz)) {
    finishQuestion(null);
  }
}

function startQuiz() {
  quiz = makeQuiz(QUESTIONS, quiz);
  showQuestion();
}

// Shows the current question with its 4 options, and starts the 20-second timer (R1, R6, R7).
function showQuestion() {
  const question = quiz.questions[quiz.index];
  const isLast = quiz.index === quiz.questions.length - 1;

  showScreen("question");
  progressText.textContent = `Question ${quiz.index + 1} of ${quiz.questions.length}`;
  questionText.textContent = question.text;
  feedbackText.textContent = "";
  feedbackText.className = "feedback";
  nextButton.textContent = isLast ? "See results" : "Next";
  nextButton.disabled = true;

  optionsBox.replaceChildren(...question.options.map((text, choice) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "option";
    button.dataset.choice = choice;
    button.textContent = text;
    button.addEventListener("click", guard(() => chooseOption(choice)));
    return button;
  }));

  deadline = Date.now() + SECONDS_PER_QUESTION * 1000;
  updateTimer();
  clearInterval(timer);
  timer = setInterval(tick, 200);
}

// Called when an option is clicked (R3, E2, E3).
function chooseOption(choice) {
  if (isFinished(quiz)) return;
  // If the time ran out just before this click, the question is already timed out (E3).
  if (secondsLeft(deadline, Date.now()) === 0) {
    finishQuestion(null);
    return;
  }
  finishQuestion(choice);
}

// Records the answer (or null for no answer), locks the options and shows the feedback (R3, R4, R5).
function finishQuestion(choice) {
  if (!recordAnswer(quiz, choice)) return;
  clearInterval(timer);
  updateTimer();

  const question = quiz.questions[quiz.index];
  for (const button of optionsBox.querySelectorAll("button")) {
    button.disabled = true;
    const position = Number(button.dataset.choice);
    if (position === question.correct) button.classList.add("correct");
    else if (position === choice) button.classList.add("wrong");
  }

  if (choice === null) {
    feedbackText.textContent = "Time's up";
    feedbackText.classList.add("wrong");
  } else if (choice === question.correct) {
    feedbackText.textContent = "Correct";
    feedbackText.classList.add("right");
  } else {
    feedbackText.textContent = "Wrong";
    feedbackText.classList.add("wrong");
  }

  nextButton.disabled = false;
  nextButton.focus();
}

// Moves to the next question, or to the result after the last one (R7, R8).
function nextClicked() {
  if (!isFinished(quiz)) return;
  if (isComplete(quiz)) {
    showResult();
    return;
  }
  goToNext(quiz);
  showQuestion();
}

// Shows the score and the review, and saves the best score if it was beaten (R8, R10, E9, E10).
function showResult() {
  clearInterval(timer);
  const score = getScore(quiz);
  const previousBest = best;

  if (best === null || score > best) {
    best = score;
    saveBest(score);
  }

  scoreText.textContent = `You scored ${score} out of ${quiz.questions.length}`;
  resultBest.textContent = `Best: ${bestText(best)}`;
  newBestText.textContent = score > (previousBest ?? 0) ? "New best score!" : "";

  reviewList.replaceChildren(...quiz.questions.map((question, i) => {
    const choice = quiz.answers[i];
    const item = document.createElement("li");

    const questionLine = document.createElement("p");
    questionLine.className = "review-question";
    questionLine.textContent = question.text;

    const yourAnswer = document.createElement("p");
    yourAnswer.textContent = `Your answer: ${choice === null ? "No answer" : question.options[choice]}`;

    const correctAnswer = document.createElement("p");
    correctAnswer.textContent = `Correct answer: ${question.options[question.correct]}`;

    const verdict = document.createElement("p");
    const right = choice === question.correct;
    verdict.className = right ? "right" : "wrong";
    verdict.textContent = right ? "Right" : "Wrong";

    item.append(questionLine, yourAnswer, correctAnswer, verdict);
    return item;
  }));

  showScreen("result");
}

startButton.addEventListener("click", guard(startQuiz));
nextButton.addEventListener("click", guard(nextClicked));
againButton.addEventListener("click", guard(startQuiz));

// On load, show the start screen with the saved best score (R10, E5, E6).
startBest.textContent = `Best: ${bestText(best)}`;
showScreen("start");
