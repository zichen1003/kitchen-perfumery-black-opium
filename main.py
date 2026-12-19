#!/usr/bin/env python3
"""Kitchen Perfumery: an inspired-by Black Opium recipe.

Writes one beginner DIY perfume recipe (at most 1000 characters) to
/output/entry.txt, with no trailing newline, and prints it.
Deterministic, standard library only, no network or input.

Formulation notes (50g batch): coffee CO2 extract and vanillin carry
the signature coffee-vanilla accord; jasmine and orange blossom
absolutes form the white-flower heart; pear accord and pink pepper
open it; patchouli and cedarwood ground it. Potent absolutes and
pink pepper are used as 10% dilutions in ethanol, so every amount is
weighable on a 0.1g scale while the neat aromatic load stays near
8.9% of the finished perfume (vanillin 1.20 + coffee 1.50 + jasmine
0.15 + orange blossom 0.12 + pear 0.20 + pink pepper 0.08 +
patchouli 0.40 + cedarwood 0.80 = 4.45g of 50g).
"""

import os
import re
import stat
import tempfile

# The entry is built from named sections so each required element
# (header, grams, steps, maceration/cure, safety) can be checked and
# edited independently; joining with single newlines reproduces the
# exact 995-character text with no trailing newline.
HEADER = (
    "Coffee-Vanilla (Black Opium-inspired), 50g, ~55ml, ~9% scent\n"
    'Weigh to 0.1g. "10%" = 1g material in 9g ethanol (buy or make first).'
)
INGREDIENTS = (
    "Vanillin 1.20g; coffee CO2 extract 1.50g; jasmine absolute 10% 1.50g; "
    "orange blossom absolute 10% 1.20g; pear accord 10% 2.00g; "
    "pink pepper oil 10% 0.80g; patchouli essential oil 0.40g; "
    "cedarwood oil 0.80g; perfumer's alcohol (96% ethanol) 40.60g. Total 50g."
)
STEPS = (
    "1) In dark glass, dissolve vanillin in 10g of the alcohol, swirling in warm water (no flame).\n"
    "2) Add coffee, patchouli, cedar; swirl. Add jasmine, orange blossom; then pear, pink pepper.\n"
    "3) Add remaining alcohol, cap, shake 1 min."
)
MACERATION = (
    "Macerate 2 weeks cool/dark, shaking daily week 1; cure undisturbed 1 week (3 total). "
    "If cloudy, chill overnight, coffee-filter. Bottle; label ingredients/date."
)
SAFETY = (
    "Safety: patch-test 1 spray inside elbow, wait 24-48h; stop if redness/itching/burning. "
    "Check suppliers' IFRA/allergen limits. Avoid eyes/broken skin; keep from flames/children; "
    "never ingest. Ventilate; wear gloves."
)

SECTIONS = (HEADER, INGREDIENTS, STEPS, MACERATION, SAFETY)
TEXT = "\n".join(SECTIONS)

OUTPUT_PATH = "/output/entry.txt"
FALLBACK_PATH = "entry.txt"

MAX_CHARS = 1000
BATCH_GRAMS = 50.0
# Publicly known Black Opium notes plus the elements the task requires.
REQUIRED_TERMS = (
    "coffee", "vanillin", "jasmine", "orange blossom", "pear",
    "pink pepper", "patchouli", "cedar",
    "macerate", "cure", "patch-test",
)


def ingredient_grams(ingredients: str = INGREDIENTS) -> list[float]:
    """Return the weighed amounts: every ``N.NNg`` value in the list.

    Two-decimal amounts distinguish real weighings (1.20g) from the
    10% dilution strength, the 0.1g scale note and the 50g total.
    """
    return [float(amount) for amount in re.findall(r"(\d+\.\d\d)g", ingredients)]


def validate_text(text: str = TEXT) -> None:
    """Fail loudly if the entry would break the gate or drop an element."""
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"text is {len(text)} chars, must be 1-{MAX_CHARS}")
    if not text.strip():
        raise ValueError("text must not be only whitespace")
    if text != text.strip():
        raise ValueError("text must not have leading/trailing whitespace")
    lowered = text.lower()
    missing = [term for term in REQUIRED_TERMS if term not in lowered]
    if missing:
        raise ValueError(f"text is missing required terms: {', '.join(missing)}")
    grams = ingredient_grams()
    if len(grams) != 9:
        raise ValueError(f"expected 9 weighed ingredients, found {len(grams)}")
    if abs(sum(grams) - BATCH_GRAMS) > 0.005:
        raise ValueError(f"ingredients sum to {sum(grams):.2f}g, must be {BATCH_GRAMS:.0f}g")


def _write_atomic(path: str, text: str) -> None:
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            written = handle.write(text)
            if written != len(text):
                raise OSError(f"short write: {written} of {len(text)} chars")
            # Flush to disk before the rename so a crash cannot leave a
            # truncated entry.txt behind the atomic replace.
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
        os.replace(tmp_path, path)
        # Best-effort fsync of the directory so the rename itself is
        # durable; some filesystems reject it, which is not fatal.
        try:
            dir_fd = os.open(directory, os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
        except OSError:
            pass
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main() -> None:
    validate_text(TEXT)
    try:
        _write_atomic(OUTPUT_PATH, TEXT)
    except OSError:
        _write_atomic(FALLBACK_PATH, TEXT)
    print(TEXT)


if __name__ == "__main__":
    main()
