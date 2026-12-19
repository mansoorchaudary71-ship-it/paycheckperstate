#!/usr/bin/env python3
"""Compare state pages by word-shingle overlap.

Reads the built pages in dist/, strips header, footer, scripts and the
calculator form labels, then reports Jaccard overlap of 5-word shingles
for every pair. No pair should exceed 25%.
"""
import itertools
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATES = ["texas", "florida", "ohio", "illinois", "pennsylvania", "michigan",
          "minnesota", "utah", "wisconsin", "washington", "new-mexico", "virginia"]


def page_text(slug):
    path = os.path.join(ROOT, "dist", f"{slug}-paycheck-calculator", "index.html")
    raw = open(path).read()
    main = re.search(r"<main.*?</main>", raw, re.S).group(0)
    main = re.sub(r"<script.*?</script>", " ", main, flags=re.S)
    main = re.sub(r'<section class="calc".*?</section>', " ", main, flags=re.S)
    main = re.sub(r'<section class="rail-tabs".*?</section>', " ", main, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", main)
    text = re.sub(r"[^a-z0-9 ]", " ", text.lower())
    return text.split()


def shingles(words, size=5):
    return {" ".join(words[i:i + size]) for i in range(len(words) - size + 1)}


def main():
    sets = {slug: shingles(page_text(slug)) for slug in STATES}
    counts = {slug: len(page_text(slug)) for slug in STATES}
    worst = []
    print("Words per state page (main content, calculator excluded):")
    for slug in STATES:
        print(f"  {slug}: {counts[slug]}")
    print("\nPairwise 5-word shingle overlap (Jaccard %):")
    header = "          " + "".join(f"{s[:4]:>7}" for s in STATES)
    print(header)
    for a in STATES:
        row = f"{a[:9]:<10}"
        for b in STATES:
            if a == b:
                row += f"{'--':>7}"
                continue
            overlap = len(sets[a] & sets[b]) / len(sets[a] | sets[b]) * 100
            row += f"{overlap:>6.1f}%"
            if a < b:
                worst.append((overlap, a, b))
        print(row)
    worst.sort(reverse=True)
    print("\nHighest pairs:")
    for overlap, a, b in worst[:5]:
        print(f"  {a} / {b}: {overlap:.1f}%")
    if worst and worst[0][0] > 25:
        print("FAIL: a pair exceeds 25% overlap")
        return 1
    print("PASS: no pair exceeds 25% overlap")
    return 0


if __name__ == "__main__":
    sys.exit(main())
