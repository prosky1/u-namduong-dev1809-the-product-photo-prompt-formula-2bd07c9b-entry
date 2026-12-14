#!/usr/bin/env python3
"""Product-photo prompt formula entry.

The entry is assembled from an ordered sequence of small fragments:
first the fill-in template (one fragment per slot, in shooting order),
then the same sequence with every slot resolved for one concrete mug.
Keeping both passes as fragment lists makes the template/example
parallelism explicit and lets the gate check run before any I/O.
"""

from pathlib import Path

OUTPUT_PATH = Path("/output/entry.txt")

# Shared tail: constraints that apply identically to template and example.
TAIL_FRAGMENTS = [
    "no props/text/hands,",
    "square crop,",
    "generous margin.",
]

# Lighting recipe, reused verbatim inside the slot and in the example.
LIGHTING = "large softbox left, white bounce right, gentle rim light"
STYLE = "premium e-commerce, true color, crisp texture, soft shadow"
ANGLE = "45° three-quarter"
BACKGROUND = "seamless warm-white"


def template_fragments():
    """Ordered fragments for the fill-in formula half."""
    slots = [
        ("product + material/color", None),
        ("angle", ANGLE),
        ("lens", "85mm"),
        ("lighting", LIGHTING),
        ("background", BACKGROUND),
        ("style", STYLE),
    ]
    rendered = []
    for name, default in slots:
        if default is None:
            rendered.append(f"[{name}]")
        else:
            rendered.append(f"[{name}: {default}]")
    # "on" only precedes the background slot; splice it in positionally.
    rendered[4] = "on " + rendered[4]
    return [
        "FORMULA: Studio photo of " + rendered[0] + ",",
        "centered at " + rendered[1] + ",",
        rendered[2] + ",",
        rendered[3] + ",",
        rendered[4] + ",",
        rendered[5] + ",",
    ]


def example_fragments():
    """Ordered fragments for the worked-example half (slots resolved)."""
    return [
        "EXAMPLE: Studio photo of a matte sage ceramic mug,",
        f"centered at {ANGLE},",
        "85mm,",
        LIGHTING + ",",
        f"on {BACKGROUND},",
        STYLE + ",",
    ]


def assemble_entry():
    """Join template + tail, then example + tail, with single spaces."""
    halves = []
    for head in (template_fragments(), example_fragments()):
        halves.append(" ".join(head + TAIL_FRAGMENTS))
    return " ".join(halves)


def check_gate(text):
    """Competition gate: UTF-8 text, 1-780 characters, under 120 words.

    Also asserts every required slot label survives assembly, so a
    future fragment edit cannot silently drop a slot.
    """
    problems = []
    if not 1 <= len(text) <= 780:
        problems.append(f"character count {len(text)} outside 1-780")
    word_count = len(text.split())
    if word_count >= 120:
        problems.append(f"word count {word_count} not under 120")
    for marker in (
        "[product + material/color]",
        "[angle:",
        "[lens:",
        "[lighting:",
        "[background:",
        "[style:",
        "EXAMPLE:",
    ):
        if marker not in text:
            problems.append(f"missing required marker {marker!r}")
    if text != text.strip():
        problems.append("leading/trailing whitespace present")
    text.encode("utf-8")  # raises if not encodable as UTF-8
    if problems:
        raise ValueError("gate check failed: " + "; ".join(problems))
    return len(text), word_count


def write_entry(text):
    """Write exactly `text` (no trailing newline) to /output/entry.txt."""
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_bytes(text.encode("utf-8"))


def main():
    entry = assemble_entry()
    char_count, word_count = check_gate(entry)
    write_entry(entry)
    print(f"wrote {OUTPUT_PATH}: {char_count} characters, {word_count} words")


if __name__ == "__main__":
    main()
