// Saves and loads the best score (R10, E6, E7, E8). Only this file uses localStorage.

const BEST_KEY = "timed-quiz-best";

// Kept in memory too, so the best score still works when localStorage is blocked (E8).
let memoryBest = null;

// A score is a whole number from 0 to 10.
function isValidScore(value) {
  return Number.isInteger(value) && value >= 0 && value <= 10;
}

// Returns the saved best score, or null if there is none, it is damaged, or storage is blocked (E6, E7, E8).
function loadBest() {
  let saved;
  try {
    saved = localStorage.getItem(BEST_KEY);
  } catch (error) {
    return memoryBest;
  }
  if (saved === null) return null;
  if (!/^\d+$/.test(saved)) return null;
  const score = Number(saved);
  return isValidScore(score) ? score : null;
}

// Saves the best score. If storage is blocked, it is kept until the page is closed or reloaded (E8).
function saveBest(score) {
  memoryBest = score;
  try {
    localStorage.setItem(BEST_KEY, String(score));
  } catch (error) {
    // Storage is blocked: the score stays in memory only.
  }
}
