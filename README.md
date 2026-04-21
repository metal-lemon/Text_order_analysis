# Mandarin Learning Data Analysis

A tool for generating optimized Mandarin Chinese lesson sequences using story coverage analysis.

## Project Purpose

Analyze Chinese story corpora to generate lesson sequences that optimize character and word coverage for language learners. The tool supports three algorithms (v1, v2, v3) to select stories in different ways for learning.

## How to Run

### Full Pipeline (with setup)
```bash
# First run: create cached data
python coverage_optimization_v3.py --setup

# Generate lessons
python coverage_optimization_v3.py -n 1000 -a v1    # Character-first
python coverage_optimization_v3.py -n 1000 -a v2    # Word-first
python coverage_optimization_v3.py -n 1000 -a v3    # Random
```

### Analyze Existing Results
```bash
# Calculate coverage percentages
python coverage_calculator.py lessons/take\ 7/run_summary_1000_v1.json > output.csv

# Extract raw counts
python calculate_coverage_count.py lessons/take\ 7/run_summary_1000_v1.json > output.csv
```

## File Descriptions

### Scripts
| Script | Purpose |
|--------|--------|
| `coverage_optimization_v3.py` | Main pipeline: analyzes stories, calculates coverage, generates lessons |
| `coverage_calculator.py` | Calculates char%/word% coverage from run_summary JSON |
| `calculate_coverage_count.py` | Extracts new_chars/new_words counts from run_summary JSON |

### Data Files
| File | Description |
|------|-------------|
| `hsk_words.json` | HSK vocabulary (levels 1-2, 1265 words) |
| `hsk_unique_chars.json` | Unique characters from HSK words |
| `corpus_stories.json` | Story corpus (2679 stories) |
| `dictionary.json` | Chinese-English dictionary |

### Cached Data (auto-generated)
| File | Description |
|------|-------------|
| `data/corpus_word_seg.json` | Pre-segmented corpus with word counts |
| `data/hsk_words_v2.json` | Cached HSK vocabulary |
| `data/hsk_chars_from_words.json` | Cached characters |

### Outputs
| File | Description |
|------|-------------|
| `lessons/take 7/run_summary_1000_v1.json` | Generated lessons using v1 algorithm |
| `lessons/take 7/run_summary_1000_v2.json` | Generated lessons using v2 algorithm |
| `lessons/take 7/run_summary_1000_v3.json` | Generated lessons using v3 algorithm |

## Algorithms

### v1 - Character-First
Selects stories that maximize cumulative character coverage. Prioritizes stories with the most new characters for the learner.

**Use case**: Learners focused on learning characters first.

### v2 - Word-First
Selects stories that maximize cumulative word coverage. Prioritizes stories with the most new words for the learner.

**Use case**: Learners focused on learning vocabulary (words) first.

### v3 - Random
Randomly selects available stories. No optimization.

**Use case**: Diverse/experimental coverage, testing baseline performance.

## Data Sources

- **HSK Words**: Official HSK vocabulary lists (levels 1-2)
- **Stories**: Children's stories in Simplified Chinese
- **Dictionary**: CEDICT-based Chinese-English definitions

## Output Format

Each run generates `run_summary_1000_v*.json` with structure:
```json
{
  "run_config": { "algorithm": "v1", "num_lessons_requested": 1000, ... },
  "aggregate_stats": { "avg_coverage_percent": 98.64, ... },
  "lessons": [
    {
      "lesson_num": 1,
      "story_id": 2121,
      "coverage_percent": 91.79,
      "unique_chars_in_story": 134,
      "new_chars_learned": 11,
      "unique_words_in_story": 127,
      "new_words_learned": 36
    },
    ...
  ]
}
```