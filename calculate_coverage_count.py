#!/usr/bin/env python3
"""
Extract new characters and new words counts from run_summary JSON.
Outputs CSV: lesson, new_characters, new_words
"""

import json
import sys
import csv

def main():
    if len(sys.argv) != 2:
        print("Usage: python calculate_coverage_count.py <run_summary.json>")
        sys.exit(1)

    json_path = sys.argv[1]
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    writer = csv.writer(sys.stdout)
    writer.writerow(["lesson", "new_characters", "new_words"])

    for lesson in data.get("lessons", []):
        lesson_num = lesson.get("lesson_num")
        if lesson_num is None:
            continue

        new_chars = lesson.get("new_chars_learned")
        new_words = lesson.get("new_words_learned")

        writer.writerow([lesson_num, new_chars, new_words])

if __name__ == "__main__":
    main()