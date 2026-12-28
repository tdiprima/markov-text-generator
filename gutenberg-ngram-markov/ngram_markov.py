"""N-gram Markov chain text generator trained on a Project Gutenberg novel.

Default corpus: Jane Austen's Pride and Prejudice. Each state is an n-word
phrase (default 3); transitions are count / total probabilities.
"""
import argparse
import hashlib
import os
import random
import re

import requests

DEFAULT_URL = 'https://www.gutenberg.org/files/1342/1342-0.txt'
DEFAULT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pride_and_prejudice.txt')


def cache_path(url):
    """One cache file per URL, so changing --url never reuses another corpus."""
    if url == DEFAULT_URL:
        return DEFAULT_PATH
    # hash, not the URL's own filename: keeps the path inside this folder
    name = f'corpus_{hashlib.sha256(url.encode()).hexdigest()[:16]}.txt'
    return os.path.join(os.path.dirname(DEFAULT_PATH), name)


def download_novel(url, path):
    """Download the corpus once; reuse the local copy afterwards."""
    if os.path.exists(path):
        return path
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    if not response.text.strip():
        raise ValueError(f'Empty corpus from {url}')
    # same directory as path, so os.replace is atomic; readers never see a partial file
    tmp_path = f'{path}.{os.getpid()}.tmp'
    try:
        with open(tmp_path, 'w', encoding='utf-8') as f:
            f.write(response.text)
        os.replace(tmp_path, path)
    except BaseException:  # include Ctrl-C
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise
    return path


def read_novel(novel_path):
    """Return non-empty lines up to the '----------' separator."""
    txt = []
    with open(novel_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line == '----------':
                break
            if line != '':
                txt.append(line)
    return txt


def clean_words(lines):
    """Tokenize lines into words with regex \\b\\w+\\b."""
    words = []
    for line in lines:
        words.extend(re.findall(r'\b\w+\b', line))
    return words


def make_markov_model(cleaned_text, n_gram=3):
    """Map each n-word phrase to probabilities of the following n-word phrase."""
    markov_model = {}
    for i in range(len(cleaned_text) - n_gram):
        curr_state = ' '.join(cleaned_text[i:i + n_gram])
        next_state = ' '.join(cleaned_text[i + n_gram:i + 2 * n_gram])
        transitions = markov_model.setdefault(curr_state, {})
        transitions[next_state] = transitions.get(next_state, 0) + 1

    for transition in markov_model.values():
        total = sum(transition.values())
        for state, count in transition.items():
            transition[state] = count / total
    return markov_model


def generate_story(markov_model, limit=100, start='love'):
    """Sample up to `limit` next states, stopping early at a dead end."""
    curr_state = start
    story = [curr_state]
    for _ in range(limit):
        transitions = markov_model.get(curr_state)
        if not transitions:
            break
        curr_state = random.choices(list(transitions), list(transitions.values()))[0]
        story.append(curr_state)
    return ' '.join(story)


def int_at_least(minimum):
    """Return an argparse type that rejects integers below `minimum`."""
    def integer(value):
        number = int(value)
        if number < minimum:
            raise argparse.ArgumentTypeError(f'must be at least {minimum}, got {number}')
        return number
    return integer


def main():
    parser = argparse.ArgumentParser(description='Generate text with an n-gram Markov chain.')
    parser.add_argument('--file', help='Local text file (skips download)')
    parser.add_argument('--url', default=DEFAULT_URL, help='Corpus URL to download')
    parser.add_argument('--n-gram', type=int_at_least(1), default=3)
    parser.add_argument('--limit', type=int_at_least(0), default=100, help='Number of transitions to sample')
    parser.add_argument('--start', help='Starting phrase (must be a state in the model)')
    parser.add_argument('--seed', type=int)
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    path = args.file or download_novel(args.url, cache_path(args.url))
    lines = read_novel(path)
    words = clean_words(lines)
    print('Number of lines =', len(lines))
    print('Number of words =', len(words))

    model = make_markov_model(words, args.n_gram)
    print('Number of states =', len(model))
    if not model:
        parser.error('Corpus too short for this n-gram size.')

    start = args.start or random.choice(list(model))
    if start not in model:
        parser.error(f'Start state {start!r} not in model.')
    print('Generated story:\n', generate_story(model, args.limit, start))


if __name__ == '__main__':
    main()
