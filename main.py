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
import stat
import tempfile

TEXT = """Coffee-Vanilla (Black Opium-inspired), 50g, ~55ml, ~9% scent
Weigh to 0.1g. "10%" = 1g material in 9g ethanol (buy or make first).
Vanillin 1.20g; coffee CO2 extract 1.50g; jasmine absolute 10% 1.50g; orange blossom absolute 10% 1.20g; pear accord 10% 2.00g; pink pepper oil 10% 0.80g; patchouli essential oil 0.40g; cedarwood oil 0.80g; perfumer's alcohol (96% ethanol) 40.60g. Total 50g.
1) In dark glass, dissolve vanillin in 10g of the alcohol, swirling in warm water (no flame).
2) Add coffee, patchouli, cedar; swirl. Add jasmine, orange blossom; then pear, pink pepper.
3) Add remaining alcohol, cap, shake 1 min.
Macerate 2 weeks cool/dark, shaking daily week 1; cure undisturbed 1 week (3 total). If cloudy, chill overnight, coffee-filter. Bottle; label ingredients/date.
Safety: patch-test 1 spray inside elbow, wait 24-48h; stop if redness/itching/burning. Check suppliers' IFRA/allergen limits. Avoid eyes/broken skin; keep from flames/children; never ingest. Ventilate; wear gloves."""

OUTPUT_PATH = "/output/entry.txt"
FALLBACK_PATH = "entry.txt"


def _write_atomic(path: str, text: str) -> None:
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        os.chmod(tmp_path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main() -> None:
    assert 1 <= len(TEXT) <= 1000, f"text is {len(TEXT)} chars, must be 1-1000"
    assert TEXT.strip(), "text must not be only whitespace"
    try:
        _write_atomic(OUTPUT_PATH, TEXT)
    except OSError:
        _write_atomic(FALLBACK_PATH, TEXT)
    print(TEXT)


if __name__ == "__main__":
    main()
