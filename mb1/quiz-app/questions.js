// The 10 questions. `correct` is the position of the right option, counting from 0.
const QUESTIONS = [
  {
    text: "Which HTML tag makes a link?",
    options: ["<a>", "<p>", "<img>", "<div>"],
    correct: 0
  },
  {
    text: "Which HTML tag is the largest heading?",
    options: ["<h6>", "<h1>", "<head>", "<heading>"],
    correct: 1
  },
  {
    text: "Which CSS property changes the colour of text?",
    options: ["font-color", "text-color", "color", "foreground"],
    correct: 2
  },
  {
    text: "Which CSS property adds space inside an element, between its content and its border?",
    options: ["margin", "padding", "spacing", "border-gap"],
    correct: 1
  },
  {
    text: "Which keyword declares a variable that cannot be reassigned in modern JavaScript?",
    options: ["var", "let", "const", "fixed"],
    correct: 2
  },
  {
    text: "What does typeof [] return in JavaScript?",
    options: ["\"array\"", "\"object\"", "\"list\"", "\"undefined\""],
    correct: 1
  },
  {
    text: "Which array method adds an item to the end of an array?",
    options: ["push()", "pop()", "shift()", "unshift()"],
    correct: 0
  },
  {
    text: "Which attribute sets the image file for an <img> tag?",
    options: ["href", "src", "link", "path"],
    correct: 1
  },
  {
    text: "Which JavaScript method finds an element by its id?",
    options: ["document.getElementById()", "document.findId()", "document.selectId()", "document.getById()"],
    correct: 0
  },
  {
    text: "What does === check in JavaScript?",
    options: ["The value only, after converting types", "The value and the type, with no conversion", "Whether a value is assigned", "Whether two objects are the same reference"],
    correct: 1
  }
];

if (typeof module !== "undefined") module.exports = { QUESTIONS };
