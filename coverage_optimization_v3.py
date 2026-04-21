import json
import sys
import io
import pkuseg
import re
import os
import csv
import random
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_DIR = r'C:\Users\Lapushka\Desktop\mandarin_app\data_analysis_proj'

punctuation_set = {
    '。', '！', '？', '，', '、', '；', '：', '"', '"', ''', ''',
    '（', '）', '【', '】', '《', '》', '—', '…', '·', '『', '』',
    '«', '»', '‹', '›',
    '.', ',', ';', ':', '!', '?', '"', "'", '(', ')', '[', ']',
    '{', '}', '<', '>', '-', '_', '/', '\\', '|', '@', '#',
    '$', '%', '^', '&', '*', '+', '=', '~', '`',
    '…', '——', '──',
    ' ', '\n', '\t', '\r', '\u3000',
    '"', '"', ''', ''', '`', '´'
}

def is_punctuation(char):
    return char in punctuation_set

def is_word_punctuation_only(word):
    return all(is_punctuation(c) for c in word)

def get_median(lst):
    sorted_lst = sorted(lst)
    n = len(sorted_lst)
    if n == 0:
        return 0
    if n % 2 == 0:
        return (sorted_lst[n//2 - 1] + sorted_lst[n//2]) / 2
    else:
        return sorted_lst[n//2]

def get_sentences(text):
    sentences = re.split(r'([。！？])', text)
    result = []
    current = ''
    for part in sentences:
        if part in '。！？':
            current += part
            if current.strip():
                result.append(current.strip())
            current = ''
        else:
            current += part
    if current.strip():
        result.append(current.strip())
    return result

seg = pkuseg.pkuseg()

DATA_DIR = f'{BASE_DIR}\\data'


def run_setup():
    print("\n=== SETUP: PRE-PROCESSING DATA ===")
    
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        print(f"Created data folder: {DATA_DIR}")
    
    # Process HSK words
    print("\nProcessing HSK words...")
    with open(f'{BASE_DIR}\\hsk_words.json', 'r', encoding='utf-8') as f:
        hsk_data = json.load(f)
    
    hsk_words_level1 = [w['word'] for w in hsk_data['level1']]
    hsk_words_level2 = [w['word'] for w in hsk_data['level2']]
    all_hsk_words = sorted(set(hsk_words_level1) | set(hsk_words_level2))
    
    hsk_words_v2 = {
        'level1': hsk_words_level1,
        'level2': hsk_words_level2,
        'all': all_hsk_words,
        'count': len(all_hsk_words)
    }
    
    with open(f'{DATA_DIR}\\hsk_words_v2.json', 'w', encoding='utf-8') as f:
        json.dump(hsk_words_v2, f, ensure_ascii=False, indent=2)
    print(f"Saved: {DATA_DIR}\\hsk_words_v2.json (count: {len(all_hsk_words)})")
    
    # Extract characters from HSK words
    hsk_chars_from_words = sorted(set(c for w in all_hsk_words for c in w))
    
    with open(f'{DATA_DIR}\\hsk_chars_from_words.json', 'w', encoding='utf-8') as f:
        json.dump({'unique_chars': hsk_chars_from_words, 'count': len(hsk_chars_from_words)}, f, ensure_ascii=False, indent=2)
    print(f"Saved: {DATA_DIR}\\hsk_chars_from_words.json (count: {len(hsk_chars_from_words)})")
    
    # Process corpus stories with word segmentation
    print("\nProcessing corpus stories (segmenting with pkuseg)...")
    print("This may take a few minutes...")
    
    with open(f'{BASE_DIR}\\corpus_stories.json', 'r', encoding='utf-8') as f:
        stories = json.load(f)
    
    print(f"Loaded {len(stories)} stories")
    
    corpus_all_words = []
    corpus_all_chars = []
    stories_results = []
    
    for i, story in enumerate(stories):
        if (i + 1) % 500 == 0:
            print(f"  Processed {i + 1}/{len(stories)} stories...")
        
        content = story['content']
        
        words = seg.cut(content)
        filtered_words = [w for w in words if not is_word_punctuation_only(w)]
        
        chars = [c for c in content if c.strip() and not c.isspace()]
        filtered_chars = [c for c in chars if not is_punctuation(c)]
        
        unique_words = set(filtered_words)
        unique_chars = set(filtered_chars)
        
        corpus_all_words.extend(filtered_words)
        corpus_all_chars.extend(filtered_chars)
        
        stories_results.append({
            'id': story['id'],
            'title': story['title'],
            'words': filtered_words,
            'unique_words': sorted(list(unique_words)),
            'chars': filtered_chars,
            'unique_chars': sorted(list(unique_chars))
        })
    
    corpus_unique_words = set(corpus_all_words)
    corpus_unique_chars = set(corpus_all_chars)
    
    corpus_output = {
        'stories': stories_results,
        'corpus_totals': {
            'word_count': len(corpus_all_words),
            'unique_words_count': len(corpus_unique_words),
            'unique_words': sorted(list(corpus_unique_words)),
            'char_count': len(corpus_all_chars),
            'unique_chars_count': len(corpus_unique_chars),
            'unique_chars': sorted(list(corpus_unique_chars))
        }
    }
    
    with open(f'{DATA_DIR}\\corpus_word_seg.json', 'w', encoding='utf-8') as f:
        json.dump(corpus_output, f, ensure_ascii=False, indent=2)
    
    print(f"\nSaved: {DATA_DIR}\\corpus_word_seg.json")
    print(f"  Word count: {len(corpus_all_words)}")
    print(f"  Unique words: {len(corpus_unique_words)}")
    print(f"  Char count: {len(corpus_all_chars)}")
    print(f"  Unique chars: {len(corpus_unique_chars)}")
    print("\n=== SETUP COMPLETE ===")
    print("You can now run the pipeline with cached data.")


def run_step1_analyze(use_cache=True):
    print("\n=== STEP 1: ANALYZE STORIES ===")
    
    # Check for cached data first
    cached_path = f'{DATA_DIR}\\corpus_word_seg.json'
    cached_hsk_path = f'{DATA_DIR}\\hsk_words_v2.json'
    cached_chars_path = f'{DATA_DIR}\\hsk_chars_from_words.json'
    
    if use_cache and os.path.exists(cached_path) and os.path.exists(cached_hsk_path) and os.path.exists(cached_chars_path):
        print("Loading from cached data...")
        
        with open(cached_hsk_path, 'r', encoding='utf-8') as f:
            hsk_data_v2 = json.load(f)
        
        with open(cached_chars_path, 'r', encoding='utf-8') as f:
            hsk_chars_data = json.load(f)
        
        all_hsk_words = set(hsk_data_v2['all'])
        hsk_unique_chars_from_words = set(hsk_chars_data['unique_chars'])
        
        with open(cached_path, 'r', encoding='utf-8') as f:
            cached_data = json.load(f)
        
        stories_results = []
        for story in cached_data['stories']:
            stories_results.append({
                'id': story['id'],
                'title': story['title'],
                'word_count': len(story['words']),
                'unique_words_count': len(story['unique_words']),
                'unique_words': story['unique_words'],
                'char_count': len(story['chars']),
                'unique_chars_count': len(story['unique_chars']),
                'unique_chars': story['unique_chars']
            })
        
        output = {
            'hsk_words': {'level1': hsk_data_v2['level1'], 'level2': hsk_data_v2['level2']},
            'hsk_unique_chars': sorted(list(hsk_unique_chars_from_words)),
            'stories': stories_results,
            'corpus_totals': cached_data['corpus_totals']
        }
        
        print(f"Loaded {len(stories_results)} stories from cache")
        print(f"HSK words: {len(all_hsk_words)}, HSK chars: {len(hsk_unique_chars_from_words)}")
    else:
        print("Running fresh analysis (no cache found)...")
        
        with open(f'{BASE_DIR}\\corpus_stories.json', 'r', encoding='utf-8') as f:
            stories = json.load(f)

        with open(f'{BASE_DIR}\\hsk_words.json', 'r', encoding='utf-8') as f:
            hsk_data = json.load(f)

        hsk_words_level1 = set(w['word'] for w in hsk_data['level1'])
        hsk_words_level2 = set(w['word'] for w in hsk_data['level2'])
        all_hsk_words = hsk_words_level1 | hsk_words_level2

        print(f"Loaded {len(stories)} stories")
        print(f"HSK L1: {len(hsk_words_level1)}, L2: {len(hsk_words_level2)}, Total: {len(all_hsk_words)}")

        corpus_all_words = []
        corpus_all_chars = []

        stories_results = []

        for story in stories:
            content = story['content']
            
            words = seg.cut(content)
            
            filtered_words = [w for w in words if not is_word_punctuation_only(w)]
            
            chars = [c for c in content if c.strip() and not c.isspace()]
            filtered_chars = [c for c in chars if not is_punctuation(c)]
            
            unique_words = set(filtered_words)
            unique_chars = set(filtered_chars)
            
            corpus_all_words.extend(filtered_words)
            corpus_all_chars.extend(filtered_chars)
            
            stories_results.append({
                'id': story['id'],
                'title': story['title'],
                'word_count': len(filtered_words),
                'unique_words_count': len(unique_words),
                'unique_words': sorted(list(unique_words)),
                'char_count': len(filtered_chars),
                'unique_chars_count': len(unique_chars),
                'unique_chars': sorted(list(unique_chars))
            })

        corpus_unique_words = set(corpus_all_words)
        corpus_unique_chars = set(corpus_all_chars)

        hsk_unique_chars_from_words = set(c for w in all_hsk_words for c in w)

        output = {
            'hsk_words': hsk_data,
            'hsk_unique_chars': sorted(list(hsk_unique_chars_from_words)),
            'stories': stories_results,
            'corpus_totals': {
                'word_count': len(corpus_all_words),
                'unique_words_count': len(corpus_unique_words),
                'unique_words': sorted(list(corpus_unique_words)),
                'char_count': len(corpus_all_chars),
                'unique_chars_count': len(corpus_unique_chars),
                'unique_chars': sorted(list(corpus_unique_chars))
            }
        }
    
    with open(f'{BASE_DIR}\\analysis_output.json', 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"Analysis complete!")
    print(f"Corpus word count: {output['corpus_totals']['word_count']}")
    print(f"Corpus unique words: {output['corpus_totals']['unique_words_count']}")
    print(f"Corpus char count: {output['corpus_totals']['char_count']}")
    print(f"Corpus unique chars: {output['corpus_totals']['unique_chars_count']}")
    print("Output saved to analysis_output.json")


def run_step2_coverage(use_cache=True):
    print("\n=== STEP 2: CALCULATE COVERAGE ===")
    
    with open(f'{BASE_DIR}\\analysis_output.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Check for cached HSK data
    cached_hsk_path = f'{DATA_DIR}\\hsk_words_v2.json'
    cached_chars_path = f'{DATA_DIR}\\hsk_chars_from_words.json'
    
    if use_cache and os.path.exists(cached_hsk_path) and os.path.exists(cached_chars_path):
        print("Loading HSK data from cache...")
        with open(cached_hsk_path, 'r', encoding='utf-8') as f:
            hsk_words_v2 = json.load(f)
        hsk_words_set = set(hsk_words_v2['all'])
        
        with open(cached_chars_path, 'r', encoding='utf-8') as f:
            hsk_chars_data = json.load(f)
        hsk_chars_set = set(hsk_chars_data['unique_chars'])
    else:
        print("Loading HSK data from original files...")
        with open(f'{BASE_DIR}\\hsk_words.json', 'r', encoding='utf-8') as f:
            hsk_words_data = json.load(f)
        with open(f'{BASE_DIR}\\hsk_unique_chars.json', 'r', encoding='utf-8') as f:
            hsk_chars_data = json.load(f)

        hsk_words_set = set()
        for w in hsk_words_data['level1']:
            hsk_words_set.add(w['word'])
        for w in hsk_words_data['level2']:
            hsk_words_set.add(w['word'])

        hsk_chars_set = set(hsk_chars_data['unique_chars'])

    print(f"HSK words: {len(hsk_words_set)}, HSK chars: {len(hsk_chars_set)}")

    # Check for cached corpus data to avoid re-segmentation
    cached_corpus_path = f'{DATA_DIR}\\corpus_word_seg.json'
    
    if use_cache and os.path.exists(cached_corpus_path):
        print("Loading corpus from cache...")
        with open(cached_corpus_path, 'r', encoding='utf-8') as f:
            cached_corpus = json.load(f)
        # Build a lookup for content by story_id
        corpus_by_id = {s['id']: {'content': ''.join(s['chars']), 'words': s['words']} for s in cached_corpus['stories']}
    else:
        print("Loading corpus from original file...")
        with open(f'{BASE_DIR}\\corpus_stories.json', 'r', encoding='utf-8') as f:
            all_stories = json.load(f)
        corpus_by_id = {s['id']: s for s in all_stories}

    stories_results = []
    unique_word_pcts = []
    total_word_pcts = []
    unique_char_pcts = []
    total_char_pcts = []

    for story in data['stories']:
        story_id = story['id']
        title = story['title']
        word_count = story['word_count']
        unique_words_count = story['unique_words_count']
        unique_words = story['unique_words']
        char_count = story['char_count']
        unique_chars_count = story['unique_chars_count']
        unique_chars = story['unique_chars']
        
        known_words = []
        unknown_words = []
        for w in unique_words:
            if is_word_punctuation_only(w):
                continue
            if w in hsk_words_set:
                known_words.append(w)
            else:
                unknown_words.append(w)
        
        unique_word_coverage_pct = (len(known_words) / unique_words_count * 100) if unique_words_count > 0 else 0
        
        story_obj = corpus_by_id.get(story_id, {})
        content = story_obj.get('content', '')
        
        if use_cache and os.path.exists(cached_corpus_path):
            filtered_words = story_obj.get('words', [])
        else:
            words = seg.cut(content)
            filtered_words = [w for w in words if not is_word_punctuation_only(w)]
        
        total_word_occurrences = len(filtered_words)
        known_word_occurrences = sum(1 for w in filtered_words if w in hsk_words_set)
        total_word_coverage_pct = (known_word_occurrences / total_word_occurrences * 100) if total_word_occurrences > 0 else 0
        
        known_chars = []
        unknown_chars = []
        for c in unique_chars:
            if is_punctuation(c):
                continue
            if c in hsk_chars_set:
                known_chars.append(c)
            else:
                unknown_chars.append(c)
        
        unique_char_coverage_pct = (len(known_chars) / unique_chars_count * 100) if unique_chars_count > 0 else 0
        
        if use_cache and os.path.exists(cached_corpus_path):
            all_chars = story_obj.get('chars', [])
        else:
            all_chars = [c for c in content if c.strip() and not c.isspace() and not is_punctuation(c)]
        
        total_char_occurrences = len(all_chars)
        known_char_occurrences = sum(1 for c in all_chars if c in hsk_chars_set)
        total_char_coverage_pct = (known_char_occurrences / total_char_occurrences * 100) if total_char_occurrences > 0 else 0
        
        stories_results.append({
            'id': story_id,
            'title': title,
            'word_count': word_count,
            'unique_words_count': unique_words_count,
            'unique_word_coverage_percent': round(unique_word_coverage_pct, 2),
            'hsk_known_words': sorted(known_words),
            'hsk_unknown_words': sorted(unknown_words),
            'total_word_occurrences': total_word_occurrences,
            'total_word_coverage_percent': round(total_word_coverage_pct, 2),
            'char_count': char_count,
            'unique_chars_count': unique_chars_count,
            'unique_char_coverage_percent': round(unique_char_coverage_pct, 2),
            'hsk_known_chars': sorted(known_chars),
            'hsk_unknown_chars': sorted(unknown_chars),
            'total_char_occurrences': total_char_occurrences,
            'total_char_coverage_percent': round(total_char_coverage_pct, 2)
        })
        
        unique_word_pcts.append(unique_word_coverage_pct)
        total_word_pcts.append(total_word_coverage_pct)
        unique_char_pcts.append(unique_char_coverage_pct)
        total_char_pcts.append(total_char_coverage_pct)

    num_stories = len(stories_results)

    output = {
        'stories': stories_results,
        'corpus_summary': {
            'stories_count': num_stories,
            'unique_word_coverage': {
                'min': round(min(unique_word_pcts), 2),
                'max': round(max(unique_word_pcts), 2),
                'mean': round(sum(unique_word_pcts) / num_stories, 2),
                'median': round(get_median(unique_word_pcts), 2)
            },
            'total_word_coverage': {
                'min': round(min(total_word_pcts), 2),
                'max': round(max(total_word_pcts), 2),
                'mean': round(sum(total_word_pcts) / num_stories, 2),
                'median': round(get_median(total_word_pcts), 2)
            },
            'unique_char_coverage': {
                'min': round(min(unique_char_pcts), 2),
                'max': round(max(unique_char_pcts), 2),
                'mean': round(sum(unique_char_pcts) / num_stories, 2),
                'median': round(get_median(unique_char_pcts), 2)
            },
            'total_char_coverage': {
                'min': round(min(total_char_pcts), 2),
                'max': round(max(total_char_pcts), 2),
                'mean': round(sum(total_char_pcts) / num_stories, 2),
                'median': round(get_median(total_char_pcts), 2)
            }
        }
    }

    with open(f'{BASE_DIR}\\step2_output.json', 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"Coverage analysis complete!")
    print(f"Stories processed: {num_stories}")
    print(f"Unique Word % - Min: {output['corpus_summary']['unique_word_coverage']['min']}%, Max: {output['corpus_summary']['unique_word_coverage']['max']}%, Mean: {output['corpus_summary']['unique_word_coverage']['mean']}%, Median: {output['corpus_summary']['unique_word_coverage']['median']}%")
    print(f"Total Word % - Min: {output['corpus_summary']['total_word_coverage']['min']}%, Max: {output['corpus_summary']['total_word_coverage']['max']}%, Mean: {output['corpus_summary']['total_word_coverage']['mean']}%, Median: {output['corpus_summary']['total_word_coverage']['median']}%")
    print(f"Unique Char % - Min: {output['corpus_summary']['unique_char_coverage']['min']}%, Max: {output['corpus_summary']['unique_char_coverage']['max']}%, Mean: {output['corpus_summary']['unique_char_coverage']['mean']}%, Median: {output['corpus_summary']['unique_char_coverage']['median']}%")
    print(f"Total Char % - Min: {output['corpus_summary']['total_char_coverage']['min']}%, Max: {output['corpus_summary']['total_char_coverage']['max']}%, Mean: {output['corpus_summary']['total_char_coverage']['mean']}%, Median: {output['corpus_summary']['total_char_coverage']['median']}%")
    print("Output saved to step2_output.json")


def run_step3_generate(algorithm, num_lessons, generate_files, new_chain=False):
    print(f"\n=== STEP 3: GENERATE LESSONS (Algorithm: {algorithm}, new_chain={new_chain}) ===")
    
    with open(f'{BASE_DIR}\\hsk_unique_chars.json', 'r', encoding='utf-8') as f:
        hsk_chars_data = json.load(f)
        hsk_chars_set = set(hsk_chars_data['unique_chars'])

    with open(f'{BASE_DIR}\\hsk_words.json', 'r', encoding='utf-8') as f:
        hsk_words_data = json.load(f)
        hsk_words_set = set()
        for w in hsk_words_data['level1']:
            hsk_words_set.add(w['word'])
        for w in hsk_words_data['level2']:
            hsk_words_set.add(w['word'])

    print(f"HSK chars: {len(hsk_chars_set)}, HSK words: {len(hsk_words_set)}")

    history_path = f'{BASE_DIR}\\lessons\\story_history.json'
    lessons_dir = f'{BASE_DIR}\\lessons'
    if not os.path.exists(lessons_dir):
        os.makedirs(lessons_dir)

    # For v3, always start new chain
    if algorithm == 'v3':
        new_chain = True

    # NEW CHAIN: Clean up existing data
    if new_chain:
        print("\n=== STARTING NEW CHAIN - CLEANUP ===")
        
        # 1. Clear story_history.json
        if os.path.exists(history_path):
            with open(history_path, 'w', encoding='utf-8') as f:
                json.dump([], f)
            print(f"Cleared: {history_path}")
        
        # 2. Delete all lesson_*.json files
        if os.path.exists(lessons_dir):
            for f in os.listdir(lessons_dir):
                if f.startswith('lesson_') and f.endswith('.json'):
                    os.remove(os.path.join(lessons_dir, f))
                    print(f"Deleted: {f}")
        
        print("=== CLEANUP COMPLETE ===\n")
        
        # Start fresh
        story_history = []
        learned_story_ids = []
        cumulative_known_chars = set(hsk_chars_set)
        cumulative_known_words = set(hsk_words_set)
    else:
        try:
            with open(history_path, 'r', encoding='utf-8') as f:
                story_history = json.load(f)
        except FileNotFoundError:
            story_history = []

        learned_story_ids = [h['story_id'] for h in story_history]
        
        cumulative_known_chars = set(hsk_chars_set)
        cumulative_known_words = set(hsk_words_set)

        for h in story_history:
            cumulative_known_chars.update(h.get('known_chars', []))
            cumulative_known_words.update(h.get('known_words', []))

    print(f"Learned stories: {len(learned_story_ids)}")
    print(f"Cumulative known chars: {len(cumulative_known_chars)}")
    print(f"Cumulative known words: {len(cumulative_known_words)}")

    with open(f'{BASE_DIR}\\dictionary.json', 'r', encoding='utf-8') as f:
        dictionary_data = json.load(f)

    dictionary_by_word = {entry['word']: entry for entry in dictionary_data}

    print(f"Dictionary entries: {len(dictionary_by_word)}")

    with open(f'{BASE_DIR}\\step2_output.json', 'r', encoding='utf-8') as f:
        step2_data = json.load(f)

    with open(f'{BASE_DIR}\\corpus_stories.json', 'r', encoding='utf-8') as f:
        corpus_stories = json.load(f)
        corpus_by_id = {s['id']: s for s in corpus_stories}

    lessons_dir = f'{BASE_DIR}\\lessons'
    if not os.path.exists(lessons_dir):
        os.makedirs(lessons_dir)

    for lesson_num in range(1, num_lessons + 1):
        actual_lesson_num = len(story_history) + 1
        
        available_stories = [s for s in step2_data['stories'] if s['id'] not in learned_story_ids]

        if not available_stories:
            print("No more stories available!")
            break

        print(f"\n--- Lesson {actual_lesson_num}: {len(available_stories)} stories available ---")

        # V3: Random selection
        if algorithm == 'v3':
            best_story_full = random.choice(available_stories)
            best_story_id = best_story_full['id']
            
            # Calculate coverage for display purposes
            if algorithm == 'v3':
                known_chars_set = set(best_story_full.get('hsk_known_chars', []))
                unknown_chars_set = set(best_story_full.get('hsk_unknown_chars', []))
                known_words_set = set(best_story_full.get('hsk_known_words', []))
                unknown_words_set = set(best_story_full.get('hsk_unknown_words', []))
                
                char_unique_items = known_chars_set | unknown_chars_set
                known_in_cumulative_chars = char_unique_items.intersection(cumulative_known_chars)
                char_coverage_pct = (len(known_in_cumulative_chars) / len(char_unique_items) * 100) if len(char_unique_items) > 0 else 0
                
                word_unique_items = known_words_set | unknown_words_set
                known_in_cumulative_words = word_unique_items.intersection(cumulative_known_words)
                word_coverage_pct = (len(known_in_cumulative_words) / len(word_unique_items) * 100) if len(word_unique_items) > 0 else 0
                
                coverage_pct = (char_coverage_pct + word_coverage_pct) / 2
            
            best_story = {
                'story_id': best_story_full['id'],
                'title': best_story_full['title'],
                'unique_items': list(known_chars_set | unknown_chars_set | known_words_set | unknown_words_set),
                'coverage_percent': round(coverage_pct, 2)
            }
            
            print(f"Randomly selected: Story {best_story_id} - {best_story['title']}")
            print(f"Coverage: {best_story['coverage_percent']}%")
        else:
            story_scores = []
            for s in available_stories:
                if algorithm == 'v1':
                    known_chars_set = set(s.get('hsk_known_chars', []))
                    unknown_chars_set = set(s.get('hsk_unknown_chars', []))
                    unique_items = known_chars_set | unknown_chars_set
                    
                    known_in_cumulative = unique_items.intersection(cumulative_known_chars)
                    
                    if len(unique_items) > 0:
                        coverage_pct = (len(known_in_cumulative) / len(unique_items)) * 100
                    else:
                        coverage_pct = 0
                else:
                    known_words_set = set(s.get('hsk_known_words', []))
                    unknown_words_set = set(s.get('hsk_unknown_words', []))
                    unique_items = known_words_set | unknown_words_set
                    
                    known_in_cumulative = unique_items.intersection(cumulative_known_words)
                    
                    if len(unique_items) > 0:
                        coverage_pct = (len(known_in_cumulative) / len(unique_items)) * 100
                    else:
                        coverage_pct = 0

                story_scores.append({
                    'story_id': s['id'],
                    'title': s['title'],
                    'unique_items': list(unique_items),
                    'coverage_percent': round(coverage_pct, 2)
                })

            story_scores.sort(key=lambda x: x['coverage_percent'], reverse=True)

            print(f"Top 5 stories by coverage ({algorithm}):")
            for i, ss in enumerate(story_scores[:5]):
                print(f"  {i+1}. ID {ss['story_id']}: {ss['title']} - {ss['coverage_percent']}%")

            best_story = story_scores[0]
            best_story_id = best_story['story_id']
            best_story_full = next((s for s in step2_data['stories'] if s['id'] == best_story_id), None)

            print(f"\nSelected: Story {best_story_id} - {best_story['title']}")

        # Store new items BEFORE updating cumulative (so we can calculate what's truly new)
        # All algorithms track BOTH chars and words for consistent output
        if algorithm == 'v1':
            new_chars_this_lesson = len(set(best_story_full.get('hsk_unknown_chars', [])) - cumulative_known_chars)
            new_words_this_lesson = len(set(best_story_full.get('hsk_unknown_words', [])) - cumulative_known_words)
            story_all_chars = set(best_story_full.get('hsk_known_chars', [])) | set(best_story_full.get('hsk_unknown_chars', []))
            story_all_words = set(best_story_full.get('hsk_known_words', [])) | set(best_story_full.get('hsk_unknown_words', []))
            cumulative_known_chars.update(story_all_chars)
            cumulative_known_words.update(story_all_words)
            unknown_items_raw = best_story_full.get('hsk_unknown_chars', []) + best_story_full.get('hsk_unknown_words', [])
            known_items = best_story_full.get('hsk_known_chars', []) + best_story_full.get('hsk_known_words', [])
            item_type = 'char'
        elif algorithm == 'v2':
            new_chars_this_lesson = len(set(best_story_full.get('hsk_unknown_chars', [])) - cumulative_known_chars)
            new_words_this_lesson = len(set(best_story_full.get('hsk_unknown_words', [])) - cumulative_known_words)
            story_all_chars = set(best_story_full.get('hsk_known_chars', [])) | set(best_story_full.get('hsk_unknown_chars', []))
            story_all_words = set(best_story_full.get('hsk_known_words', [])) | set(best_story_full.get('hsk_unknown_words', []))
            cumulative_known_chars.update(story_all_chars)
            cumulative_known_words.update(story_all_words)
            unknown_items_raw = best_story_full.get('hsk_unknown_chars', []) + best_story_full.get('hsk_unknown_words', [])
            known_items = best_story_full.get('hsk_known_chars', []) + best_story_full.get('hsk_known_words', [])
            item_type = 'word'
        else:  # v3
            new_chars_this_lesson = len(set(best_story_full.get('hsk_unknown_chars', [])) - cumulative_known_chars)
            new_words_this_lesson = len(set(best_story_full.get('hsk_unknown_words', [])) - cumulative_known_words)
            
            story_all_chars = set(best_story_full.get('hsk_known_chars', [])) | set(best_story_full.get('hsk_unknown_chars', []))
            story_all_words = set(best_story_full.get('hsk_known_words', [])) | set(best_story_full.get('hsk_unknown_words', []))
            
            cumulative_known_chars.update(story_all_chars)
            cumulative_known_words.update(story_all_words)
            
            unknown_items_raw = best_story_full.get('hsk_unknown_chars', []) + best_story_full.get('hsk_unknown_words', [])
            known_items = best_story_full.get('hsk_known_chars', []) + best_story_full.get('hsk_known_words', [])
            item_type = 'mixed'

        story_full = corpus_by_id.get(best_story_id)
        content = story_full['content'] if story_full else ''

        unknown_items_data = []

        if item_type == 'word' or item_type == 'mixed':
            for word in unknown_items_raw[:50]:
                if is_word_punctuation_only(word):
                    continue
                
                example_sentences = []
                for sent in get_sentences(content):
                    if word in sent:
                        example_sentences.append(sent)
                        if len(example_sentences) >= 10:
                            break
                
                if example_sentences:
                    dict_entry = dictionary_by_word.get(word, None)
                    pinyin = dict_entry.get('pinyin', 'N/A') if dict_entry else 'N/A'
                    meaning = dict_entry.get('meaning', 'N/A') if dict_entry else 'N/A'
                    
                    unknown_items_data.append({
                        'word': word,
                        'pinyin': pinyin,
                        'meaning': meaning,
                        'example_sentences': example_sentences
                    })

        filtered_unknown_items = [c for c in unknown_items_raw if not is_punctuation(c)]
        filtered_known_items = [c for c in known_items if not is_punctuation(c)]

        unknown_items_with_def = []
        for c in filtered_unknown_items:
            dict_entry = dictionary_by_word.get(c, None)
            pinyin = dict_entry.get('pinyin', 'N/A') if dict_entry else 'N/A'
            meaning = dict_entry.get('meaning', 'N/A') if dict_entry else 'N/A'
            unknown_items_with_def.append({
                'char': c,
                'pinyin': pinyin,
                'meaning': meaning
            })

        known_items_with_def = []
        for c in filtered_known_items:
            dict_entry = dictionary_by_word.get(c, None)
            pinyin = dict_entry.get('pinyin', 'N/A') if dict_entry else 'N/A'
            meaning = dict_entry.get('meaning', 'N/A') if dict_entry else 'N/A'
            known_items_with_def.append({
                'char': c,
                'pinyin': pinyin,
                'meaning': meaning
            })

        lesson_data = {
            'lesson_num': actual_lesson_num,
            'story_id': best_story_id,
            'title': best_story['title'],
            'algorithm': algorithm,
            'coverage_percent': best_story['coverage_percent'],
            'unique_items_count': len(best_story['unique_items']),
            'cumulative_known_chars': len(cumulative_known_chars),
            'cumulative_known_words': len(cumulative_known_words),
            'hsk_unknown_chars': unknown_items_with_def,
            'hsk_known_chars': known_items_with_def,
            'hsk_unknown_words': unknown_items_data,
            'hsk_known_words': known_items,
            'content': content[:2000]
        }

        if generate_files:
            lesson_path = f'{lessons_dir}\\lesson_{actual_lesson_num}.json'
            with open(lesson_path, 'w', encoding='utf-8') as f:
                json.dump(lesson_data, f, ensure_ascii=False, indent=2)
            print(f"Saved lesson to {lesson_path}")

        history_entry = {
            'lesson_num': actual_lesson_num,
            'story_id': best_story_id,
            'title': best_story['title'],
            'algorithm': algorithm,
            'coverage_percent': best_story['coverage_percent'],
            'known_chars': list(set(best_story_full.get('hsk_known_chars', [])) | set(best_story_full.get('hsk_unknown_chars', []))),
            'known_words': list(set(best_story_full.get('hsk_known_words', [])) | set(best_story_full.get('hsk_unknown_words', []))),
            'new_chars_this_lesson': new_chars_this_lesson,
            'new_words_this_lesson': new_words_this_lesson
        }
        story_history.append(history_entry)
        learned_story_ids.append(best_story_id)

        with open(history_path, 'w', encoding='utf-8') as f:
            json.dump(story_history, f, ensure_ascii=False, indent=2)

        print(f"Updated history: {history_path}")
        print(f"=== Lesson {actual_lesson_num} SUMMARY ===")
        print(f"Story {best_story_id} - {best_story['title']}")
        print(f"Algorithm: {algorithm}, Coverage: {best_story['coverage_percent']}%")
        print(f"Unique {item_type}s: {len(best_story['unique_items'])}")
        print(f"New this lesson - chars: {new_chars_this_lesson}, words: {new_words_this_lesson}")
        print(f"Cumulative known chars: {len(cumulative_known_chars)}, words: {len(cumulative_known_words)}")

    print(f"\n=== FULL PIPELINE COMPLETE ===")
    print(f"Lessons generated: {len(story_history)}")
    print(f"History saved to: {history_path}")

    # Generate summary files
    print("\n=== GENERATING SUMMARY FILES ===")
    
    coverage_values = [h['coverage_percent'] for h in story_history]
    
    summary_data = {
        'run_config': {
            'algorithm': algorithm,
            'num_lessons_requested': num_lessons,
            'lessons_generated': len(story_history),
            'generate_files': generate_files,
            'new_chain': new_chain,
            'timestamp': datetime.now().isoformat()
        },
        'aggregate_stats': {
            'total_lessons': len(story_history),
            'total_stories_available': len(step2_data['stories']),
            'avg_coverage_percent': round(sum(coverage_values) / len(coverage_values), 2) if coverage_values else 0,
            'min_coverage_percent': round(min(coverage_values), 2) if coverage_values else 0,
            'max_coverage_percent': round(max(coverage_values), 2) if coverage_values else 0,
            'final_cumulative_chars': len(cumulative_known_chars),
            'final_cumulative_words': len(cumulative_known_words)
        },
        'lessons': []
    }
    
    for i, h in enumerate(story_history):
        story_data = next((s for s in step2_data['stories'] if s['id'] == h['story_id']), {})
        all_chars = set(story_data.get('hsk_known_chars', [])) | set(story_data.get('hsk_unknown_chars', []))
        all_words = set(story_data.get('hsk_known_words', [])) | set(story_data.get('hsk_unknown_words', []))
        
        new_chars = h.get('new_chars_this_lesson', 0)
        new_words = h.get('new_words_this_lesson', 0)
        
        summary_data['lessons'].append({
            'lesson_num': h['lesson_num'],
            'story_id': h['story_id'],
            'title': h['title'],
            'coverage_percent': h['coverage_percent'],
            'unique_chars_in_story': len(all_chars),
            'new_chars_learned': new_chars,
            'unique_words_in_story': len(all_words),
            'new_words_learned': new_words
        })
    
    # Write JSON summary
    json_path = f'{lessons_dir}\\run_summary.json'
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(summary_data, f, ensure_ascii=False, indent=2)
    print(f"Saved: {json_path}")
    
    # Write CSV summary
    csv_path = f'{lessons_dir}\\run_summary.csv'
    with open(csv_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['lesson_num', 'story_id', 'title', 'coverage_%', 'unique_chars', 'new_chars', 'unique_words', 'new_words'])
        for lesson in summary_data['lessons']:
            writer.writerow([
                lesson['lesson_num'],
                lesson['story_id'],
                lesson['title'],
                lesson['coverage_percent'],
                lesson['unique_chars_in_story'],
                lesson['new_chars_learned'],
                lesson['unique_words_in_story'],
                lesson['new_words_learned']
            ])
    print(f"Saved: {csv_path}")
    print("=== SUMMARY COMPLETE ===")


def main():
    import argparse
    from datetime import datetime
    
    parser = argparse.ArgumentParser(description='Coverage Optimization V3')
    parser.add_argument('--setup', action='store_true', help='Run setup step to create cached data files')
    parser.add_argument('-n', '--num_lessons', type=int, default=None, help='Number of lessons to generate')
    parser.add_argument('-g', '--generate', action='store_true', help='Generate lesson files (default: no files)')
    parser.add_argument('-a', '--algorithm', choices=['v1', 'v2', 'v3'], default=None, help='Algorithm: v1=char, v2=word, v3=random')
    parser.add_argument('--new-chain', action='store_true', help='Start a new chain (clear history, delete lesson files, clean intermediate files)')
    args = parser.parse_args()
    
    print("=" * 50)
    print("COVERAGE OPTIMIZATION V3 - Random Selection")
    print("=" * 50)
    
    # Handle setup mode
    if args.setup:
        run_setup()
        # If no other args, exit after setup
        if args.num_lessons is None:
            print("\nSetup complete. Run again with -n to generate lessons.")
            return
    
    # Interactive prompts if not provided via CLI
    if args.num_lessons is not None:
        num_lessons = args.num_lessons
    else:
        while True:
            try:
                num_input = input("\nHow many lessons to generate? ")
                num_lessons = int(num_input)
                if num_lessons > 0:
                    break
                print("Please enter a positive number.")
            except ValueError:
                print("Please enter a valid number.")
    
    if args.generate is not None:
        generate_files = args.generate
    else:
        while True:
            gen_input = input("Generate lesson files? (y/n): ").strip().lower()
            if gen_input in ['y', 'n']:
                generate_files = (gen_input == 'y')
                break
            print("Please enter 'y' or 'n'.")
    
    if args.algorithm is not None:
        algorithm = args.algorithm
    else:
        while True:
            algo_input = input("Algorithm: (v1) char coverage, (v2) word coverage, or (v3) random: ").strip().lower()
            if algo_input in ['v1', 'v2', 'v3']:
                algorithm = algo_input
                break
            print("Please enter 'v1', 'v2', or 'v3'.")
    
    # For v3, always use new chain (user can override in v1/v2 if they want to continue)
    if algorithm == 'v3':
        new_chain = True
        print("v3 mode: Starting fresh (new chain)")
    elif args.new_chain:
        new_chain = True
    else:
        while True:
            chain_input = input("Start a new chain? (y/n): ").strip().lower()
            if chain_input in ['y', 'n']:
                new_chain = (chain_input == 'y')
                break
            print("Please enter 'y' or 'n'.")
    
    print(f"\nRunning pipeline with: {num_lessons} lessons, files={generate_files}, algorithm={algorithm}, new_chain={new_chain}")
    
    # Check for cached data availability
    cached_path = f'{DATA_DIR}\\corpus_word_seg.json'
    use_cache = os.path.exists(cached_path)
    
    if use_cache:
        print("Using cached data from data/ folder (fast mode)")
    else:
        print("No cached data found, will run full analysis (slow mode)")
    
    run_step1_analyze(use_cache=use_cache)
    run_step2_coverage(use_cache=use_cache)
    run_step3_generate(algorithm, num_lessons, generate_files, new_chain)


if __name__ == '__main__':
    main()
