# Timed Quiz App: requirements

Status: draft for vyshu to review, 2 January 2027.
Items marked **(assumed)** were not in the original rules. They are suggested defaults and are easy to change.

## 1. Goal

Build a small quiz that runs in the browser. It shows one question at a time with a 20-second timer, then a result screen with the score and a review of every answer. The player tries to beat a best score that is remembered after the page is reloaded.

It is for practising screens, a timer and browser storage, using HTML, CSS and JavaScript.

It is done when every check in section 6 passes.

## 2. Features

| # | Feature | Covered by |
|---|---|---|
| F1 | Start screen that begins a 10-question quiz | R1 |
| F2 | Questions in a different order each time | R2 |
| F3 | One answer per question, with right or wrong shown at once | R3, R4 |
| F4 | 20-second timer on each question | R5 |
| F5 | Next button that works only after the question is finished | R6, R7 |
| F6 | Result screen with the score and a review | R8, R9 |
| F7 | Saved best score | R10 |
| F8 | Layout that fits a phone | R11 |

**Out of scope (assumed):** user accounts, online scores, sound, pausing, going back to an earlier question, difficulty levels, choosing a topic, editing questions in the app.

## 3. Screens and starting values

```
[ Start ] --> [ Question + timer ] --> [ Result + review ]
                 ^            |
                 +--- Next ---+
```

What each screen shows **(assumed, apart from the items in your rules)**:

```
START                    QUESTION                     RESULT
+--------------------+   +------------------------+   +------------------------+
| Timed Quiz         |   | Question 1 of 10   20s |   | You scored 7 out of 10 |
| 10 questions,      |   |                        |   | Best: 8 out of 10      |
| 20 seconds each    |   | The question text      |   |                        |
|                    |   | [ Option 1           ] |   | 1. Question text       |
| Best: 8 out of 10  |   | [ Option 2           ] |   |    Your answer: ...    |
|                    |   | [ Option 3           ] |   |    Correct answer: ... |
| [ Start ]          |   | [ Option 4           ] |   | 2. ...                 |
|                    |   |                        |   |                        |
|                    |   | [ Next ] (disabled)    |   | [ Play again ]         |
+--------------------+   +------------------------+   +------------------------+
```

| Setting | Value |
|---|---|
| Questions in a quiz | The same 10 every time, in a new order |
| Topic | HTML, CSS and JavaScript basics, for beginners |
| Options for each question | 4, with exactly 1 correct |
| Time for each question | 20 seconds |
| Score **(assumed)** | 1 point for each correct answer, so 0 to 10. No points for speed and none taken away |
| Smallest screen **(assumed)** | 320 pixels wide |
| How it opens **(assumed)** | Open `index.html` in a current version of Chrome, Edge, Firefox or Safari. Nothing to install, and no internet needed |

## 4. Rules

R1 to R6, R8, R10 and R11 are the rules from the original request. R7 comes from the Next arrow in the sketch. R9 is **(assumed)**, because the request mentions starting again but not how.

| # | When this happens | This must happen |
|---|---|---|
| R1 | You click Start | "Question 1 of 10" appears with 4 options |
| R2 | You start the quiz again | The questions come in a different order |
| R3 | You click an option | Right or wrong is shown, and the answer locks |
| R4 | You click another option after answering | Nothing changes |
| R5 | You do not answer for 20 seconds | It counts as wrong, and Next is enabled |
| R6 | You click Next before answering | Not allowed: the button is disabled |
| R7 | You click Next after answering or running out of time | The next question appears with a full 20 seconds, no option chosen and Next disabled |
| R8 | You finish the last question | The score and a review of each answer are shown |
| R9 | You click Play again on the result screen | A new quiz starts at question 1 with score 0. The best score is kept |
| R10 | You beat your best score and reload the page | The new best score is still shown (localStorage) |
| R11 | You open it on a phone-sized screen | Everything fits without sideways scrolling |

**Details that make the rules exact (assumed):**

- **Order (R2):** the order is random, but never the same as the quiz just before it. The 4 options keep their places.
- **Right or wrong (R3):** the words "Correct" or "Wrong" appear, not only a colour. After a wrong answer, the correct option is marked too.
- **Timer (R3, R5):** it counts down in whole seconds from 20 and stops when you answer. At 0 the options lock, "Time's up" appears and the correct option is marked.
- **Last question (R8):** its feedback is shown first. The Next button then says "See results" and opens the result screen.
- **Review (R8):** it lists all 10 questions in the order you saw them, with your answer, the correct answer and right or wrong. A question that ran out of time says "No answer".
- **Best score (R10):** it changes only when the new score is higher. It is saved as soon as the result screen opens, and "New best score!" is shown.

## 5. Error and edge cases

R5 and R6 above are the error cases from the original request. The ones below are assumed.

| # | Case | Expected behaviour |
|---|---|---|
| E1 | Start or Next is double-clicked quickly | It counts once. No question is skipped |
| E2 | Two options are clicked very quickly | Only the first one counts |
| E3 | An option is clicked just as the time runs out | Only whichever came first counts. The question is never scored twice |
| E4 | You switch to another tab, or the computer sleeps, during a question | The 20 seconds keep running. If they have passed when you return, the question has timed out |
| E5 | The page is reloaded in the middle of a quiz | The start screen appears. The unfinished quiz is not scored, and the best score is unchanged |
| E6 | No best score is saved yet (first visit) | The start screen shows "Best: none yet" |
| E7 | The saved best score is damaged, such as `abc`, `-5` or `99` | It is treated as no best score, and the quiz still works |
| E8 | The browser blocks localStorage | The quiz works and keeps the best score until the page is closed or reloaded |
| E9 | The score equals the best score, or is lower | The best score stays the same, with no "New best score!" message |
| E10 | The very first quiz scores 0 | The best score becomes 0, with no "New best score!" message |
| E11 | A question or option is very long | The text wraps onto more lines. Nothing is cut off |
| E12 | A question contains characters such as `<p>` or `&` | They appear as plain text and do not change the page |
| E13 | Only the keyboard is used | Tab reaches every button that is enabled, and Enter or Space presses it |

## 6. How to check each rule

"Automatic" checks can be written as tests with a pretend clock, so that they do not really wait 20 seconds. "By hand" checks are done by using the quiz in a browser.

| Check | Steps | Pass if | How |
|---|---|---|---|
| R1 | Open the page and click Start | "Question 1 of 10", 4 options and a timer starting at 20 appear | Both |
| R2 | Note the order of the questions, finish, then play again. Automatic: repeat 100 times | The order always differs from the quiz before. Each quiz has 10 questions with no repeats | Both |
| R3 | Click the correct option on one question and a wrong option on another | "Correct", then "Wrong" with the correct option marked. The timer stops both times | Both |
| R4 | After answering, click each of the other 3 options | The chosen option, the message and the score do not change | Both |
| R5 | Do not answer, and time it with a watch | At 20 seconds "Time's up" appears, the options lock, Next is enabled and no point is added | Both |
| R6 | On a new question, click Next, then try Tab and Enter | The button is disabled and the same question stays | Both |
| R7 | Answer question 1 and click Next | "Question 2 of 10" appears with 20 seconds, no option chosen and Next disabled | Both |
| R8 | Finish a quiz with 7 right, 2 wrong and 1 timed out | The score is 7 out of 10. The review has 10 rows that match what you did, and one says "No answer" | Both |
| R9 | Click Play again on the result screen | "Question 1 of 10" appears, the score starts at 0 and the best score is unchanged | Both |
| R10 | Score higher than the best score, then reload the page | "New best score!" appears, and the start screen shows the new best after the reload | Both |
| R11 | In the browser's device view, open all 3 screens at 320 and 390 pixels wide | No sideways scrolling, and every button and all text can be seen | Both |
| E1 | Double-click Start, then answer and double-click Next | Question 1 appears, then question 2. Question 3 does not | Both |
| E2 | Click two options one straight after the other | Only the first is marked, and at most 1 point is added | Automatic |
| E3 | Answer just before 20 seconds, then let the time pass. On another question, click just after it | The first keeps your answer. The second stays timed out | Automatic |
| E4 | Start a question, use another tab for 30 seconds, then return | "Time's up" is shown | By hand |
| E5 | Reload during question 5 | The start screen appears, and the best score is unchanged | Both |
| E6 | Clear the site's saved data, then open the page | "Best: none yet" is shown | Both |
| E7 | Set the saved score to `abc`, `-5` and `99`, reloading after each | "Best: none yet" is shown each time, and a quiz can be finished | Automatic |
| E8 | Block localStorage, then finish two quizzes without reloading | No crash, and the best score from the first quiz shows in the second | Automatic |
| E9 | With a best score of 7, finish with 7, then with 5 | The best score stays 7, with no "New best score!" message | Automatic |
| E10 | With nothing saved, finish with 0 | The best score shows 0 out of 10, with no "New best score!" message | Automatic |
| E11 | Use a 300-character question and a 100-character option at 320 pixels wide | All the text can be read, with no sideways scrolling | Both |
| E12 | Use an option with the text `<p>` | The screen shows `<p>` exactly, in the question and in the review | Automatic |
| E13 | Finish a whole quiz using only Tab, Enter and Space | Every step works, and you can see which button is selected | By hand |
| Questions | Check the whole question list | Every question has text, 4 different options and exactly 1 correct answer | Automatic |
| Answers | Read through the questions | The answer marked as correct really is correct | By hand |

## 7. Decisions

| Question | Answer | Who decided |
|---|---|---|
| Which languages are used? | HTML, CSS and JavaScript | vyshu, 2 January 2027 |
| What are the questions about? | HTML, CSS and JavaScript basics | vyshu, 2 January 2027 |
| Which questions appear in a new quiz? | The same 10, in a new order | vyshu, 2 January 2027 |
