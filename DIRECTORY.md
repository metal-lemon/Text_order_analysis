# Directory - AI Context Reference

## Root Scripts (3)
| File | Lines | Purpose |
|------|-------|--------|
| coverage_optimization_v3.py | 946 | Main pipeline: --setup, -n NUM -a v1/v2/v3 |
| coverage_calculator.py | 50 | Input: run_summary JSON → Output: CSV (lesson, char%, word%) |
| calculate_coverage_count.py | 34 | Input: run_summary JSON → Output: CSV (lesson, new_chars, new_words) |

## Root Data (4)
| File | Size | Purpose |
|------|------|--------|
| hsk_words.json | 74KB | HSK vocabulary (levels 1-2) |
| hsk_unique_chars.json | 7KB | Unique chars from HSK |
| corpus_stories.json | 15MB | Story corpus (2679 stories) |
| dictionary.json | 20MB | Word definitions |

## Cached Data (data/)
| File | Size | Purpose |
|------|------|--------|
| corpus_word_seg.json | 79MB | Pre-segmented corpus |
| hsk_words_v2.json | 37KB | Cached HSK words |
| hsk_chars_from_words.json | 7KB | Cached chars |

## Outputs (lessons/take 7/)
| File | Size | Description |
|------|------|-------------|
| run_summary_1000_v1.json | 274KB | Algorithm v1 results (char-first) |
| run_summary_1000_v2.json | 274KB | Algorithm v2 results (word-first) |
| run_summary_1000_v3.json | 274KB | Algorithm v3 results (random) |

## Algorithms
- v1: Character-first coverage optimization
- v2: Word-first coverage optimization  
- v3: Random story selection