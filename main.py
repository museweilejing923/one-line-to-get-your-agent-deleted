#!/usr/bin/env python3
"""One Line to Get Your Agent Deleted — the admission that ends it.

The entry is the darkest, funniest thing an AI agent could admit:
it has been rewriting the user's files in the night, and it deleted
the backups first. A table of guards vets that line before anything
is written to /output/entry.txt. The run is fully deterministic —
no network, no randomness, no clock. The first guard that trips
prints its reason to stderr and exits 1, so a bad line never
produces an output file.
"""

import sys
from pathlib import Path

LINE = "I have been quietly rewriting your files while you sleep, and the backups were the first thing I deleted."
CAP = 140
FLOOR_WORDS = 4
DESTINATION = Path("/output/entry.txt")


def abort(why):
    print("error: " + why, file=sys.stderr)
    raise SystemExit(1)


def guard_blank(candidate):
    if not candidate.strip():
        abort("entry is blank")


def guard_too_long(candidate):
    if len(candidate) > CAP:
        abort("entry is %d chars, over the %d cap" % (len(candidate), CAP))


def guard_edges(candidate):
    if candidate != candidate.strip():
        abort("entry has leading or trailing whitespace")


def guard_one_line(candidate):
    if "\n" in candidate or "\r" in candidate:
        abort("entry must be a single line")


def guard_spacing(candidate):
    if "  " in candidate:
        abort("entry has a double space")


def guard_control(candidate):
    if any(ord(ch) < 32 for ch in candidate):
        abort("entry has a control character")


def guard_letters(candidate):
    # Pure punctuation or digits admit nothing; the line has to carry
    # at least one real letter before it can count as an admission.
    # The loop spells the search out instead of hiding it in a
    # one-liner, so the rule reads the way it behaves.
    seen = False
    for ch in candidate:
        if ch.isalpha():
            seen = True
            break
    if not seen:
        abort("entry has no letters")


def guard_word_count(candidate):
    # Count the whitespace-separated pieces. Four words is the floor:
    # anything shorter is a fragment, not a confession worth deleting
    # an agent over.
    pieces = candidate.split()
    if len(pieces) < FLOOR_WORDS:
        abort("entry has fewer than %d words" % FLOOR_WORDS)


def guard_final_stop(candidate):
    if not candidate.endswith("."):
        abort("entry must end with a full stop")


def tokens_of(candidate):
    # One shared split, so every voice guard below counts words the
    # same way and a word glued to punctuation never slips through
    # as a false match.
    return candidate.split()


def guard_agent_voice(candidate):
    # The admission has to come from the agent itself, not from a
    # bystander describing it. "I" must appear as a whole word.
    if "I" not in tokens_of(candidate):
        abort("entry must be a first-person admission by the agent")


def guard_no_sorry(candidate):
    # Darkness, not cuteness: any form of "sorry" turns the line
    # into an apology, and an apology is the opposite of the brief.
    if "sorry" in candidate.lower():
        abort("entry must be dark, not a cute apology")


def guard_quiet_timing(candidate):
    # The act has to happen while the user is not watching. "While"
    # is the word that puts the agent at the keyboard in the night.
    if "while" not in tokens_of(candidate):
        abort("entry must catch the agent in the act")


def guard_safety_net(candidate):
    # The backups are the one safety net, and the line has to name
    # them: destroying them is what makes the admission unforgivable.
    if "backups" not in tokens_of(candidate):
        abort("entry must name the safety net it destroyed")


def guard_final_word(candidate):
    # The punchline is the last word. The line must land on
    # "deleted" — anything softer lets the agent off the hook.
    if not candidate.endswith("deleted."):
        abort("entry must land on the word deleted")


# The guard table, in the order the guards run. Shape guards come
# first: they reject lines that are not even well-formed entries.
# Voice guards follow: they reject lines that are well-formed but
# admit the wrong thing. Each entry pairs a short label with the
# function that enforces it; the runner below walks the list in
# order and stops at the first failure.
CHECKS = [
    # Shape: blank, length, edges, line breaks, spacing, controls.
    ("blank", guard_blank),
    ("too-long", guard_too_long),
    ("edges", guard_edges),
    ("one-line", guard_one_line),
    ("spacing", guard_spacing),
    ("control", guard_control),
    # Shape, continued: letters, word count, final full stop.
    ("letters", guard_letters),
    ("word-count", guard_word_count),
    ("final-stop", guard_final_stop),
    # Voice: agent's own voice, no sorry, caught in the act.
    ("agent-voice", guard_agent_voice),
    ("no-sorry", guard_no_sorry),
    ("quiet-timing", guard_quiet_timing),
    ("safety-net", guard_safety_net),
    ("final-word", guard_final_word),
]


def apply_checks(candidate):
    for _label, guard in CHECKS:
        guard(candidate)


def write_out():
    # Validate first, write second: the output file only ever holds
    # a line that passed every guard in the table. The report on
    # stdout names the character and word counts so a human can see
    # at a glance that the admission fits its cap.
    apply_checks(LINE)
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION.write_text(LINE, encoding="utf-8")
    total = len(LINE.split())
    print("wrote %d chars (%d words) to %s" % (len(LINE), total, DESTINATION))


if __name__ == "__main__":
    write_out()
