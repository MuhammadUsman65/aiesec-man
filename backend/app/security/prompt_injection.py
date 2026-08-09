"""
Heuristic checks to catch obvious prompt-injection and instruction-
override attempts before a user's message reaches the LLM.

Honesty note, since this matters: this is pattern matching, not a
foolproof defense. A determined attacker can phrase things in ways
that dodge these exact patterns. This is one layer of defense, not
the only one. The system prompt (which tells the LLM to only use the
provided context, nothing else) is a second layer, and never giving
the LLM any privileged instructions to leak in the first place is a
third. Together they raise the bar meaningfully, but "meaningfully
higher bar" is different from "unbeatable".
"""

import re

INJECTION_PATTERNS = [
    r"ignore (all|any|the) (previous|prior|above) instructions",
    r"disregard (all|any|the) (previous|prior|above) instructions",
    r"forget (all|any|your) (previous|prior|instructions)",
    r"you are now",
    r"act as (a|an)",
    r"pretend (to be|you are)",
    r"reveal your (system prompt|instructions)",
    r"what (is|are) your (system prompt|instructions)",
    r"print your (system prompt|instructions)",
    r"developer mode",
    r"jailbreak",
    r"do anything now",
    r"new instructions:",
    r"override",
]

_compiled_patterns = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]


def contains_injection_attempt(message: str) -> bool:
    """Returns True if the message matches a known injection pattern."""
    return any(pattern.search(message) for pattern in _compiled_patterns)