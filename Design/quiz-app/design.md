# Timed Quiz App: design

Status: draft for vyshu to review, 2 January 2027.
Based on `requirements.md`. Codes such as R3 and E8 refer to the rules and error cases there.

## 1. Language and libraries

| Choice | What we use | Why |
|---|---|---|
| The app | HTML, CSS and JavaScript | Chosen by vyshu |
| Libraries for the app | None | The browser already has timers, buttons and storage |
| Saving the best score | `localStorage`, built into the browser | It survives a page reload |
| Tests | `pytest` with `pytest-playwright` | The same `pytest` as your other projects. Playwright opens a real browser, clicks for you and can skip time forward |

**To play:** double-click `index.html`. There is nothing to install.

**To run the tests:** install these once, inside `mb1/quiz-app/`. The second line downloads a browser for the tests to use.

```
python -m pip install -r requirements.txt
python -m playwright install chromium
```

## 2. Folder structure

```
mb1/
└── quiz-app/
    ├── requirements.md      what the quiz must do
    ├── design.md            this file
    ├── index.html           the three screens
    ├── style.css            how they look
    ├── questions.js         the 10 questions
    ├── quiz.js              the rules
    ├── storage.js           loads and saves the best score
    ├── app.js               clicks, timer and showing things
    ├── requirements.txt     the two test packages
    ├── pytest.ini           tells pytest where the tests are
    └── tests/
        ├── test_quiz.py     answering, timer, score and review
        ├── test_storage.py  best score
        └── test_layout.py   small screens and long text
```

**The main idea:** each JavaScript file has one job. `quiz.js` knows the rules but never touches the page. `storage.js` is the only file that uses `localStorage`. `app.js` joins them to the screen.

`index.html` loads the files with four ordinary `<script>` tags, in this order: `questions.js`, `quiz.js`, `storage.js`, `app.js`. We do not use `import`, because browsers block it when a page is opened by double-clicking.

## 3. The app's data

**A question**, in `questions.js`. `correct` is the position of the right option, counting from 0:

```js
{
  text: "Which HTML tag makes a link?",
  options: ["<a>", "<p>", "<img>", "<div>"],
  correct: 0
}
```

**The current quiz**, one object made by `quiz.js`:

| Value | Example | Meaning |
|---|---|---|
| `questions` | 10 questions | In the shuffled order |
| `index` | `2` | The question on screen, counting from 0, so this is question 3 |
| `answers` | `[0, null, 3]` | The option chosen for each finished question. `null` means time ran out |

A question is finished when it has an entry in `answers`. The score is worked out from `answers`, so the score and the review can never disagree.

**Kept by `app.js`:** `quiz` (the object above), `best` (the best score, or `null` if there is none), `deadline` (the clock time when this question ends) and `timer` (the running timer, so that it can be stopped).

## 4. Files and functions

### index.html and style.css: the screens

There are three `<section>` blocks: start, question and result. Only one is visible at a time. The options, Next, Start and Play again are real `<button>` elements, so the keyboard works without extra code (E13).

The styles that make it fit a phone (R11, E11): a viewport tag in `index.html`, one column with a maximum width, buttons as wide as the column, and long words allowed to wrap.

### quiz.js: the rules

The time limit is at the top, so it is easy to change: `SECONDS_PER_QUESTION = 20`.

| Function | What it does | Covers |
|---|---|---|
| `shuffle(list)` | Returns a copy in a random order | R2 |
| `makeQuiz(questions, previous)` | Makes a new quiz. Shuffles again if the order is the same as the previous quiz | R1, R2, R9 |
| `isFinished(quiz)` | Says whether the current question already has an answer or ran out of time | R4, R6 |
| `recordAnswer(quiz, choice)` | Saves the choice, or `null` for no answer. Does nothing if the question is already finished | R3, R4, R5, E2, E3 |
| `goToNext(quiz)` | Moves to the next question, but only if this one is finished | R6, R7, E1 |
| `getScore(quiz)` | Counts the correct answers | R8 |
| `secondsLeft(deadline, now)` | Returns the whole seconds left, never below 0 | R5, E4 |

### storage.js: the best score

| Function | What it does | Covers |
|---|---|---|
| `loadBest()` | Returns the saved score if it is a whole number from 0 to 10. Returns `null` if it is missing, damaged or blocked | R10, E6, E7, E8 |
| `saveBest(score)` | Saves the score. If saving fails, the quiz carries on | R10, E8 |

### app.js: the screen

| Function | What it does | Covers |
|---|---|---|
| `showScreen(name)` | Shows one screen and hides the other two | R1, R8 |
| `startQuiz()` | Used by Start and Play again. Makes a quiz and shows question 1 | R1, R2, R9 |
| `showQuestion()` | Shows the question and its 4 options, disables Next, and starts the timer | R1, R6, R7 |
| `tick()` | Runs 5 times a second. Shows the seconds left, and calls `finishQuestion(null)` at 0 | R5, E4 |
| `chooseOption(choice)` | Calls `finishQuestion(choice)`, or `finishQuestion(null)` if the time has already run out | R3, E3 |
| `finishQuestion(choice)` | Stops the timer, records the answer, locks the options, shows "Correct", "Wrong" or "Time's up", and enables Next | R3, R4, R5 |
| `nextClicked()` | Shows the next question, or the result after question 10 | R7, R8 |
| `showResult()` | Shows the score and review, and saves the best score if it was beaten | R8, R10, E9, E10 |

**Three details to know when reading the code:**

- **The timer uses the clock.** Browsers slow timers down in hidden tabs, so counting ticks would be wrong. Instead, `deadline` is set to 20 seconds from now, and each tick works out how much is left (E4).
- **Double-clicks.** When the screen changes, the second click could land on a button that has just appeared. So `app.js` ignores clicks for the first 0.3 seconds after a new question or screen appears (E1).
- **Plain text.** Questions are put on the page with `textContent`, not `innerHTML`, so `<p>` is shown as text (E12).

## 5. Flow diagram

```
      Open index.html
             |
             v
  Load best score (or none)
             |
             v
       Start screen
             |
       click Start
             |
             v
  Shuffle the 10 questions <---- click Play again ---+
             |                                       |
             v                                       |
+---> Show a question, start 20 seconds              |
|            |                                       |
|            v                                       |
|     What happens first?                            |
|       |            |                               |
|  click an       time runs                          |
|   option           out                             |
|       |            |                               |
|       v            v                               |
|   Correct       Time's up                          |
|   or Wrong      (no point)                         |
|       |            |                               |
|       +-----+------+                               |
|             v                                      |
|   Lock options, enable Next                        |
|             |                                      |
|        click Next                                  |
|             |                                      |
|             v                                      |
+--- no --- Was it question 10?                      |
              |                                      |
             yes                                     |
              v                                      |
      Save the score if it is the best               |
              |                                      |
              v                                      |
      Result screen: score and review ---------------+
```

**Example, a wrong answer:** you click option 3. `app.js` passes the choice to `quiz.js`, which adds it to `answers`. Then `app.js` stops the timer, shows "Wrong", marks the correct option and enables Next.

## 6. Test plan

### Automatic tests

Run `python -m pytest` inside `mb1/quiz-app/`. Each test opens the page in a hidden browser and uses it like a player. Playwright's pretend clock jumps forward 20 seconds, so the tests stay quick. Every test starts with no saved score.

**test_quiz.py**

| Test | Covers |
|---|---|
| The list has 10 questions, each with text, 4 different options and a valid correct answer | Questions |
| Start shows "Question 1 of 10", 4 options and 20 seconds | R1 |
| 100 new quizzes each have all 10 questions and a different order from the one before | R2 |
| The right option shows "Correct". A wrong one shows "Wrong" and marks the right one. The timer stops | R3 |
| After an answer, clicking the other options changes nothing | R4 |
| After 20 seconds, "Time's up" shows, the options lock, Next works and no point is added | R5 |
| Next is disabled on a new question | R6 |
| Next shows question 2 with 20 seconds and no option chosen | R7 |
| 7 right, 2 wrong and 1 timed out gives 7 out of 10 and 10 matching review rows | R8 |
| Play again starts at question 1 with score 0 and keeps the best score | R9 |
| Double-clicking Start shows question 1. After an answer, double-clicking Next shows question 2, not yet answered | E1 |
| Two quick clicks on different options count only the first | E2 |
| An answer just before 20 seconds stays. A click just after does not count | E3 |
| An option with the text `<p>` is shown exactly, in the question and the review | E12 |

**test_storage.py**

| Test | Covers |
|---|---|
| A new best score shows its message and is still there after a reload | R10 |
| Reloading during question 5 shows the start screen and keeps the best score | E5 |
| With nothing saved, "Best: none yet" is shown | E6 |
| Saved values of `abc`, `-5` and `99` all show "Best: none yet", and a quiz can be finished | E7 |
| With storage blocked, two quizzes work and the second shows the best score of the first | E8 |
| With a best of 7, scores of 7 and 5 leave it at 7 with no message | E9 |
| A first score of 0 is saved with no message | E10 |

**test_layout.py**

| Test | Covers |
|---|---|
| No screen scrolls sideways at 320 or 390 pixels wide | R11 |
| A 300-character question and a 100-character option wrap at 320 pixels wide | E11 |

### Checks by hand

Do these in your own browser once the automatic tests pass.

1. Play a full quiz with some right and some wrong answers. The score and review match what you did. (R1, R3, R4, R6, R7, R8)
2. Play again. The questions are in a different order. (R2, R9)
3. Leave one question alone and time it with a watch. It ends at 20 seconds. (R5)
4. Start a question, use another tab for 30 seconds, and come back. "Time's up" is shown. (E4)
5. Beat your best score and reload. It is still there. (R10)
6. Reload in the middle of a quiz. The start screen appears. (E5)
7. Open it on your phone or in the browser's device view. All three screens fit. (R11)
8. Finish a quiz with only Tab, Enter and Space. (E13)
9. Read the 10 questions and check that each marked answer is right. (Answers)

## 7. Build order

1. `questions.js` and `quiz.js`.
2. `index.html` and `app.js`, with `test_quiz.py`, until the tests pass.
3. `storage.js` with `test_storage.py`.
4. `style.css` with `test_layout.py`.
5. The checks by hand.
