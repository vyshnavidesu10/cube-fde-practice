# Timed Quiz App

A quiz that runs in the browser: 10 questions about HTML, CSS and JavaScript, with 20 seconds for each. At the end you see your score and a review of every answer. Your best score is saved in the browser.

## Run

Double-click `index.html`. There is nothing to install, and it works without the internet.

Click **Start**, choose an answer, then click **Next**. If the 20 seconds run out, the question counts as wrong.

## Test

The browser tests use Python and Microsoft Edge. From this folder:

```
python -m pip install -r requirements.txt
python -m pytest -q
```

If you do not have Edge, use the browser that Playwright downloads. In Git Bash, macOS or Linux:

```
python -m playwright install chromium
QUIZ_BROWSER_CHANNEL=chromium python -m pytest -q
```

In PowerShell, replace the last line with `$env:QUIZ_BROWSER_CHANNEL = "chromium"; python -m pytest -q`.

The rules also have quick tests that need only Node.js:

```
node --test tests/quiz.test.js
```

## Files

| File | What it does |
|---|---|
| `index.html` | The start, question and result screens |
| `style.css` | How the screens look, including on a phone |
| `questions.js` | The 10 questions |
| `quiz.js` | The rules: order, answers and score |
| `storage.js` | Loads and saves the best score |
| `app.js` | Clicks, the timer and showing things on the page |

The requirements and design are in `Design/quiz-app/`.
