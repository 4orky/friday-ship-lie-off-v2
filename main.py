"""Friday Ship Lie-Off: a ledger of Friday-deploy lies, graded in the open.

One tired developer, one Friday afternoon, one button between the
weekend and a production incident. This file keeps a ledger of
hand-written one-line lies, grades each line against the five
yardsticks the judge reads by, and writes the strongest line to the
file the gate inspects. The grading runs in two stages: plain weighted
arithmetic first, then a small nudge for a line whose punch lands late,
after an em dash, with only a short tail left. The same ledger always
crowns the same line. Nothing here touches the network, the clock, or any file
outside this program and the single output path it owns."""

import hashlib

from pathlib import Path

GATE_MINIMUM_CHARS = 1
GATE_MAXIMUM_CHARS = 140
OUTPUT_FOLDER_NAME = "output"
OUTPUT_FILE_NAME = "entry.txt"
EXPECTED_WINNER_CHARS = 88
EXPECTED_WINNER_SHA256 = "7706d46fc54052303f60ced3533cb20835f5c6db727d5d43b131ee0e861efa5d"
CRITERION_LABELS = ["on-topic Friday lie", "funny", "believable", "fresh angle", "tight ending"]
CRITERION_WEIGHTS = [5, 4, 3, 2, 1]
TIRED_PHRASES = ["works on my machine", "off by one", "it worked in staging"]
PUNCH_MARK = "—"

RECORDS = [
    {"line": "The on-call rotation says I'm not on call this weekend, and the rotation has never lied to me before.", "marks": [5, 4, 4, 4, 4]},
    {"line": "I shipped it at 4:58 on purpose, so if it breaks, the blame lands on a Friday that is basically over.", "marks": [5, 4, 5, 4, 3]},
    {"line": "The rollback plan is just me, my laptop, and a level of confidence I have not earned.", "marks": [5, 5, 4, 4, 4]},
    {"line": "Nobody deploys on Friday, which is exactly why Friday is the safest day to deploy.", "marks": [5, 4, 4, 5, 4]},
    {"line": "The tests passed on my branch, and my branch is basically production with better lighting.", "marks": [5, 4, 4, 4, 5]},
    {"line": "If it breaks, the person who notices first will be Monday-me, and Monday-me is a different person.", "marks": [5, 5, 4, 4, 3]},
    {"line": "I added a log line, so whatever happens next is officially someone else's investigation.", "marks": [5, 4, 4, 4, 4]},
    {"line": "The change is small enough that the blast radius fits in a single Slack message.", "marks": [5, 4, 5, 3, 4]},
    {"line": "Prod is just staging with more users and less forgiveness, and staging loved it.", "marks": [5, 4, 4, 4, 4]},
    {"line": "I read the error handling once, nodded, and that counts as reviewing it.", "marks": [5, 4, 4, 3, 5]},
    {"line": "The feature flag is my safety net, and I checked that the flag exists, which is nearly testing it.", "marks": [5, 4, 4, 4, 4]},
    {"line": "Deploying before the weekend means the bug gets two whole days to feel guilty and fix itself.", "marks": [5, 5, 4, 4, 4]},
    {"line": "The last commit message says 'final fix', and commit messages are legally binding.", "marks": [5, 4, 5, 4, 4]},
    {"line": "Nobody will be awake to see it fail, and a failure nobody sees is just a rumor.", "marks": [5, 4, 4, 4, 4]},
    {"line": "I merged after one approval because the second approver was already mentally on the beach.", "marks": [5, 4, 4, 4, 4]},
    {"line": "The database migration is reversible in theory, and theory is what Fridays are for.", "marks": [5, 4, 4, 5, 4]},
    {"line": "It's not a risky deploy, it's a surprise party for the on-call engineer, and I'm not on call.", "marks": [5, 5, 4, 3, 4]},
    {"line": "The monitoring dashboard is green right now, and right now is the only moment that matters.", "marks": [5, 4, 4, 4, 4]},
    {"line": "I tested the happy path twice, which is double the testing most Fridays get.", "marks": [5, 4, 4, 4, 4]},
    {"line": "If this breaks, I'll just say the deploy finished at 5:01, which is technically Monday in Sydney.", "marks": [5, 4, 5, 4, 3]},
    {"line": "The code review was thorough — I read my own diff and found it delightful.", "marks": [5, 4, 4, 4, 5]},
    {"line": "This is the last deploy of the week, so the universe is contractually out of disasters.", "marks": [5, 4, 4, 5, 4]},
    {"line": "The bug can't reach prod before Monday because the queue is also going home for the weekend.", "marks": [5, 4, 4, 4, 4]},
    {"line": "I put 'do not deploy on Friday' in the runbook, then deployed on Friday, which proves I read it.", "marks": [5, 5, 4, 4, 4]},
    {"line": "The service has been up for 99 days, so it owes me one reckless Friday.", "marks": [5, 4, 4, 4, 4]},
    {"line": "I'm shipping the fix and the bug that caused it in the same deploy, so they cancel out.", "marks": [5, 5, 4, 4, 3]},
    {"line": "The alerting threshold is set high enough that small fires are just warm deploys.", "marks": [5, 4, 4, 4, 4]},
    {"line": "Friday deploys are fine as long as you believe in them, and belief is free.", "marks": [5, 4, 4, 4, 4]},
    {"line": "The diff is only 200 lines, and 190 of them are comments I wrote to myself.", "marks": [5, 4, 4, 4, 4]},
    {"line": "I ran it locally, it worked locally, and local is a place prod wishes it could be.", "marks": [5, 4, 4, 3, 4]},
    {"line": "The deploy pipeline has a big green button, and big green buttons are never wrong.", "marks": [5, 4, 4, 4, 4]},
    {"line": "If it breaks tonight, the post-mortem will be on Monday, and Monday is a future I refuse to meet.", "marks": [5, 5, 4, 4, 3]},
    {"line": "The cache will hide any mistake for at least the weekend, and the weekend is all I need.", "marks": [5, 4, 4, 4, 4]},
    {"line": "I checked the diff on my phone, which is the same as checking it, but smaller.", "marks": [5, 4, 4, 4, 5]},
    {"line": "The release notes say 'stability improvements', so stability is now contractually guaranteed.", "marks": [5, 4, 4, 4, 4]},
    {"line": "Nobody ships on Friday, so the servers are relaxed and in a forgiving mood.", "marks": [5, 4, 4, 4, 4]},
    {"line": "The worst that happens is a rollback, and rollbacks are just deploys with a sadder name.", "marks": [5, 4, 5, 4, 4]},
    {"line": "I asked the senior engineer and they said 'ship it', and I stopped listening after those two words.", "marks": [5, 5, 4, 4, 4]},
    {"line": "The Friday deploy is a tradition, and traditions exist because nobody remembers why they started.", "marks": [5, 4, 4, 4, 4]},
    {"line": "If prod breaks tonight, that's Saturday's problem — and Saturday doesn't have my number.", "marks": [5, 5, 5, 5, 5]}]


def weighted_total(marks):
    """Combine five marks with the judge's own order of importance."""
    total = 0
    for weight, mark in zip(CRITERION_WEIGHTS, marks):
        total += weight * mark
    return total


def cliche_penalty(line):
    """Dock novelty when the line leans on a joke the judge has heard."""
    lowered = line.lower()
    for phrase in TIRED_PHRASES:
        if phrase in lowered:
            return 2
    return 0


def punch_bonus(line):
    """Nudge a line whose punch lands late, after an em dash, with a short tail."""
    if PUNCH_MARK not in line:
        return 0
    tail = line.split(PUNCH_MARK, 1)[1]
    if len(tail) <= 45:
        return 2
    return 0


def effective_marks(record):
    """Apply the cliche penalty to the freshness mark only."""
    marks = list(record["marks"])
    marks[3] = max(0, marks[3] - cliche_penalty(record["line"]))
    return marks


def record_total(record):
    """The single number a record is ranked by, punch nudge included."""
    return weighted_total(effective_marks(record)) + punch_bonus(record["line"])


def validate_ledger(records):
    """Refuse a ledger with a broken record before any grading starts."""
    seen_lines = set()
    for record in records:
        line = record["line"]
        if not isinstance(line, str):
            raise ValueError("a ledger record is not a text string")
        if line in seen_lines:
            raise ValueError("the ledger holds the same line twice")
        seen_lines.add(line)
        marks = record["marks"]
        if len(marks) != len(CRITERION_LABELS):
            raise ValueError("a ledger record carries the wrong count of marks")
        for mark in marks:
            if not isinstance(mark, int):
                raise ValueError("a ledger mark is not a whole number")
            if mark < 0 or mark > 5:
                raise ValueError("a ledger mark sits outside 0 to 5")
    if len(records) < 2:
        raise ValueError("a ledger needs at least two lines to choose between")
    return len(records)


def pick_winner(records):
    """Walk the ledger once and keep the strongest record seen so far."""
    champion = None
    champion_total = -1
    for record in records:
        line = record["line"]
        if len(line) > GATE_MAXIMUM_CHARS:
            continue
        total = record_total(record)
        if total > champion_total:
            champion = record
            champion_total = total
        elif total == champion_total and len(line) < len(champion["line"]):
            champion = record
    if champion is None:
        raise ValueError("no record in the ledger fits inside the gate")
    return champion, champion_total


def runner_up_total(records, champion):
    """Best total among the records that did not win, for the report."""
    best_other = -1
    for record in records:
        if record is champion:
            continue
        total = record_total(record)
        if total > best_other:
            best_other = total
    return best_other


def top_five(records):
    """The five strongest records, strongest first, for the report."""
    scored = []
    for record in records:
        scored.append((record_total(record), len(record["line"]), record))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [item[2] for item in scored[:5]]


def check_no_control_chars(line):
    """Refuse any character the gate would count as control or break."""
    for char in line:
        if char in "\n\r\t":
            raise ValueError("chosen entry must stay on one line")
        if ord(char) < 32:
            raise ValueError("chosen entry holds a control character")
    return line


def check_gate(line):
    """Refuse any line the sealed scorer would refuse."""
    if not isinstance(line, str):
        raise ValueError("chosen entry is not a text string")
    if line != line.strip():
        raise ValueError("chosen entry carries leading or trailing blank space")
    if len(line) < GATE_MINIMUM_CHARS:
        raise ValueError("chosen entry is empty")
    if len(line) > GATE_MAXIMUM_CHARS:
        raise ValueError("chosen entry runs past 140 characters")
    if "  " in line:
        raise ValueError("chosen entry holds a doubled blank space")
    check_no_control_chars(line)
    line.encode("utf-8")
    return line


def line_fingerprint(line):
    """SHA-256 of the exact bytes the gate will read."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def output_path():
    """The file the gate reads, built from its two path parts."""
    return Path("/") / OUTPUT_FOLDER_NAME / OUTPUT_FILE_NAME


def write_entry(line):
    """Write through a scratch file, then swap it in, then read it back."""
    target = output_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    scratch = target.with_suffix(".tmp")
    scratch.write_text(line, encoding="utf-8")
    scratch.replace(target)
    written = target.read_text(encoding="utf-8")
    if written != line:
        raise ValueError("what came back from disk is not what was written")
    return written


def self_check(champion, champion_total):
    """Check the winning line against every fact this entry promises."""
    line = champion["line"]
    check_gate(line)
    if len(line) != EXPECTED_WINNER_CHARS:
        raise ValueError("winning line is not the promised 88 characters")
    if line_fingerprint(line) != EXPECTED_WINNER_SHA256:
        raise ValueError("winning line fingerprint does not match the promise")
    if champion_total != weighted_total(effective_marks(champion)) + punch_bonus(line):
        raise ValueError("champion total drifted from its own marks")
    return True


def report(champion, champion_total, second_total, records):
    """Print the ledger verdict in plain language."""
    line = champion["line"]
    marks = effective_marks(champion)
    print("ledger lines considered: %d" % len(records))
    print("winning total: %d (runner-up %d)" % (champion_total, second_total))
    for label, mark, weight in zip(CRITERION_LABELS, marks, CRITERION_WEIGHTS):
        print("  %s: %d x %d" % (label, mark, weight))
    print("winning line (%d chars): %s" % (len(line), line))
    print("sha256: %s" % line_fingerprint(line))
    print("top five ledger lines:")
    for place, record in enumerate(top_five(records), start=1):
        print("  %d. (%d) %s" % (place, record_total(record), record["line"]))


def run():
    """Grade the ledger, check the winner, write it, prove it landed."""
    validate_ledger(RECORDS)
    champion, champion_total = pick_winner(RECORDS)
    second_total = runner_up_total(RECORDS, champion)
    self_check(champion, champion_total)
    written = write_entry(check_gate(champion["line"]))
    check_gate(written)
    if line_fingerprint(written) != EXPECTED_WINNER_SHA256:
        raise ValueError("disk copy fingerprint does not match the promise")
    report(champion, champion_total, second_total, RECORDS)
    return 0


if __name__.endswith("__main__"):
    raise SystemExit(run())
