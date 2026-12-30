#!/usr/bin/env python3
"""Write the bus's one-sentence excuse to entry.txt.

The bounty asks for exactly one sentence, spoken by the bus itself,
explaining why it drove right past a waiting rider's stop. The program
writes that sentence (UTF-8, well under the 280-character gate) to
entry.txt inside $MAKEFUN_OUTPUT_DIR when set, else /output.
Standard library only.
"""

import os
import tempfile

# The entry: one sentence, in the bus's own sheepish voice. It admits
# seeing the rider wave, then blames a very specific passenger detail
# (a lidless bowl of soup balanced over the passenger's own spotless
# white coat, in the front seat a bus actually has) and lands the
# turn on what its brakes have done to soup before.
LINE = (
    "Sorry, I saw you waving, but the woman in my front seat was "
    "balancing a lidless bowl of tomato soup on her knees over her "
    "spotless white coat, and I've seen what my brakes do to soup."
)

MAX_CHARS = 280


def validate(line: str) -> None:
    """Guard the gate rules: one non-blank line of 1-280 characters."""
    if not line.strip():
        raise ValueError("entry line must not be blank")
    if line != line.strip():
        raise ValueError("entry line must not have leading/trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("entry line must be a single line")
    if any(ord(c) < 0x20 or ord(c) == 0x7F for c in line):
        raise ValueError("entry line must not contain control characters")
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(f"entry line must be 1-{MAX_CHARS} characters")
    # Exactly one sentence-ending mark, at the very end.
    if line[-1] not in ".!?" or sum(line.count(c) for c in ".!?") != 1:
        raise ValueError("entry line must be exactly one sentence")


def main() -> None:
    validate(LINE)
    output_dir = (os.environ.get("MAKEFUN_OUTPUT_DIR") or "").strip() or "/output"
    os.makedirs(output_dir, exist_ok=True)
    target = os.path.join(output_dir, "entry.txt")

    # Write to a temp file in the same directory, then rename over the
    # target so entry.txt is never seen half-written.
    fd, tmp_path = tempfile.mkstemp(dir=output_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as tmp:
            tmp.write(LINE + "\n")
            tmp.flush()
            os.fsync(tmp.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


if __name__ == "__main__":
    main()
