"""Normalize user text for natural-sounding speech synthesis."""

from __future__ import annotations

import re

# Expand common abbreviations so TTS does not spell them out oddly.
_ABBREVIATIONS: dict[str, str] = {
  "comms": "communications",
  "asap": "as soon as possible",
  "btw": "by the way",
  "fyi": "for your information",
  "imo": "in my opinion",
  "tbh": "to be honest",
  "etc": "et cetera",
  "approx": "approximately",
  "dept": "department",
  "mgmt": "management",
  "info": "information",
  "docs": "documents",
  "pls": "please",
  "thx": "thanks",
  "msg": "message",
  "msgs": "messages",
  "hr": "H R",
  "api": "A P I",
  "ui": "U I",
  "url": "U R L",
}

_SYMBOL_REPLACEMENTS = {
  "&": " and ",
  "@": " at ",
  "%": " percent ",
  "+": " plus ",
  "=": " equals ",
  "#": " number ",
  "$": " dollars ",
  "€": " euros ",
  "£": " pounds ",
}

# Strip characters that add noise without helping speech.
_STRIP_CHARS = "*_`~^|\\<>[]{}"

_ABBREV_PATTERN = re.compile(
  r"\b(" + "|".join(re.escape(k) for k in _ABBREVIATIONS) + r")\b",
  re.IGNORECASE,
)


def normalize_for_speech(text: str) -> str:
  """Clean and expand text so TTS sounds natural, not robotic or literal."""
  text = text.strip()

  for char in _STRIP_CHARS:
    text = text.replace(char, "")

  for symbol, spoken in _SYMBOL_REPLACEMENTS.items():
    text = text.replace(symbol, spoken)

  # Collapse repeated punctuation (!!! -> !, ??? -> ?).
  text = re.sub(r"!{2,}", "!", text)
  text = re.sub(r"\?{2,}", "?", text)
  text = re.sub(r"\.{4,}", "...", text)

  # Parentheses: drop the brackets but keep the words inside.
  text = re.sub(r"\(([^)]*)\)", r" \1 ", text)

  # Expand known abbreviations (word-boundary safe).
  def _expand(match: re.Match[str]) -> str:
    word = match.group(0)
    replacement = _ABBREVIATIONS.get(word.lower(), word)
    if word[0].isupper():
      return replacement[0].upper() + replacement[1:]
    return replacement

  text = _ABBREV_PATTERN.sub(_expand, text)

  # Normalize whitespace.
  text = re.sub(r"\s+", " ", text).strip()

  return text
