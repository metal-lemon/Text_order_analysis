import csv
import os

def read_csv(filepath):
    data = {}
    for enc in ['utf-8-sig', 'utf-16', 'utf-16-le', 'latin-1']:
        try:
            with open(filepath, 'r', encoding=enc) as f:
                reader = csv.DictReader(f)
                for row in reader:
                    lesson = int(row['lesson'])
                    data[lesson] = row
            return data
        except (UnicodeDecodeError, KeyError):
            continue
    raise ValueError(f"Could not read {filepath} with any encoding")

v1_count = read_csv('for combo/coverage_count_v1.csv')
v1_cov = read_csv('for combo/coverage_v1.csv')
v2_count = read_csv('for combo/coverage_count_v2.csv')
v2_cov = read_csv('for combo/coverage_v2.csv')
v3_count = read_csv('for combo/coverage_count_v3.csv')
v3_cov = read_csv('for combo/coverage_v3.csv')

all_lessons = sorted(set(v1_count.keys()) | set(v1_cov.keys()) |
                      set(v2_count.keys()) | set(v2_cov.keys()) |
                      set(v3_count.keys()) | set(v3_cov.keys()))

with open('for combo/combined_coverage.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow([
        'lesson',
        'new_characters_v1', 'new_words_v1',
        'char_coverage%_v1', 'word_coverage%_v1',
        'new_characters_v2', 'new_words_v2',
        'char_coverage%_v2', 'word_coverage%_v2',
        'new_characters_v3', 'new_words_v3',
        'char_coverage%_v3', 'word_coverage%_v3'
    ])
    for l in all_lessons:
        row = [l]
        if l in v1_count:
            row.extend([v1_count[l]['new_characters'], v1_count[l]['new_words']])
        else:
            row.extend(['', ''])
        if l in v1_cov:
            row.extend([v1_cov[l]['char_coverage%'], v1_cov[l]['word_coverage%']])
        else:
            row.extend(['', ''])
        if l in v2_count:
            row.extend([v2_count[l]['new_characters'], v2_count[l]['new_words']])
        else:
            row.extend(['', ''])
        if l in v2_cov:
            row.extend([v2_cov[l]['char_coverage%'], v2_cov[l]['word_coverage%']])
        else:
            row.extend(['', ''])
        if l in v3_count:
            row.extend([v3_count[l]['new_characters'], v3_count[l]['new_words']])
        else:
            row.extend(['', ''])
        if l in v3_cov:
            row.extend([v3_cov[l]['char_coverage%'], v3_cov[l]['word_coverage%']])
        else:
            row.extend(['', ''])
        writer.writerow(row)

print(f"Combined {len(all_lessons)} lessons into combined_coverage.csv")