#!/usr/bin/env python3
"""
Recalculate character coverage % and word coverage % from raw counts.
Works with any JSON file that contains the lesson fields:
    - unique_chars_in_story, new_chars_learned
    - unique_words_in_story, new_words_learned

Outputs CSV: lesson, char_coverage%, word_coverage%
"""

import json
import sys
import csv

def compute_coverage(total, new):
    """Return coverage percentage or None if total is missing/zero."""
    if total and total > 0 and new is not None:
        return round((total - new) / total * 100, 2)
    return None

def main():
    if len(sys.argv) != 2:
        print("Usage: python recalc_coverage.py <run_summary.json>")
        sys.exit(1)

    json_path = sys.argv[1]
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    writer = csv.writer(sys.stdout)
    writer.writerow(["lesson", "char_coverage%", "word_coverage%"])

    for lesson in data.get("lessons", []):
        lesson_num = lesson.get("lesson_num")
        if lesson_num is None:
            continue

        char_cov = compute_coverage(
            lesson.get("unique_chars_in_story"),
            lesson.get("new_chars_learned")
        )
        word_cov = compute_coverage(
            lesson.get("unique_words_in_story"),
            lesson.get("new_words_learned")
        )

        writer.writerow([lesson_num, char_cov, word_cov])

if __name__ == "__main__":
    main()