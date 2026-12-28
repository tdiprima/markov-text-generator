"""Markov chain text generator.

Scrape an ESPN NBA article (or read a local text file), build a first-order
Markov chain of word transitions, and generate pseudo-sentences from it.
"""
import argparse
import random
import re
from collections import defaultdict

import nltk
from nltk.tokenize import sent_tokenize, word_tokenize

PLACEHOLDERS = {'PRICE': '<price>', 'FLOAT': '<float>', 'INTEGER': '<integer>'}


def get_article(article_id, description):
    """Download an ESPN NBA story and return its paragraph text."""
    import requests
    from bs4 import BeautifulSoup

    response = requests.get(
        f'https://www.espn.com/nba/story/_/id/{article_id}/{description}',
        headers={'User-Agent': 'Mozilla/5.0'},
        timeout=15,
    )
    response.raise_for_status()
    bs = BeautifulSoup(response.text, features='html.parser')
    elements_to_remove = [
        bs.find_all('ul', 'article-social'),
        bs.find_all('div', 'article-meta'),
        bs.find_all('aside'),
        bs.find_all('div', 'teads-inread'),
        bs.find_all('figure'),
        bs.find_all('div', 'cookie-overlay'),
    ]
    for element_search in elements_to_remove:
        for tag in element_search:
            tag.decompose()
    for a in bs.find_all('a'):
        a.replace_with(a.text)
    return '\n'.join(p.text for p in bs.find_all('p')).strip()


def transform_article(text):
    """Normalize text: lowercase, expand a few forms, replace numbers with placeholders."""
    document = re.sub(r'\sNo[.]\s', ' Number ', text)
    document = re.sub(r"doesn't", 'does not', document)
    document = re.sub(r"'s", '', document)
    document = document.lower()
    # before commas become spaces, so $1,200.50 stays one price
    document = re.sub(r'[$](?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)(?:[.]\d+)?', ' PRICE ', document)
    document = re.sub(r'[\n,]', ' ', document)
    document = re.sub(r'[\d]+[.][\d]+', ' FLOAT ', document)
    document = re.sub(r'[\d]+', ' INTEGER ', document)
    document = re.sub(r'[-]', ' ', document)
    return document


def tokenize_sentence(sentence):
    """Split a sentence into tokens wrapped in <start>/<end> markers."""
    sentence = re.sub(r'[.]$', '', sentence)
    return ['<start>'] + [
        PLACEHOLDERS.get(token, token) for token in word_tokenize(sentence)
    ] + ['<end>']


def build_states(sentence_tokens):
    """Map each word to the list of words that followed it (duplicates = higher odds)."""
    states = defaultdict(list)
    for tokens in sentence_tokens:
        for start, end in zip(tokens[:-1], tokens[1:]):
            states[start].append(end)
    return states


def generate_sentence(states, max_terms_per_sentence):
    """Random-walk from <start> until <end> or the word limit."""
    sentence = []
    current_state = random.choice(states['<start>'])
    while current_state != '<end>' and len(sentence) < max_terms_per_sentence:
        sentence.append(current_state)
        current_state = random.choice(states[current_state])
    if sentence:
        sentence[0] = sentence[0].capitalize()
    return ' '.join(sentence) + '.'


def build_model(text):
    document = transform_article(text)
    return build_states(tokenize_sentence(s) for s in sent_tokenize(document))


def ensure_nltk_data():
    """Download the English sentence tokenizer if missing; LookupError if still unavailable."""
    resource = 'tokenizers/punkt_tab/english'
    try:
        nltk.data.find(resource)
    except LookupError:
        nltk.download('punkt_tab', quiet=True)
        nltk.data.find(resource)


def int_at_least(minimum):
    """Return an argparse type that rejects integers below `minimum`."""
    def integer(value):
        number = int(value)
        if number < minimum:
            raise argparse.ArgumentTypeError(f'must be at least {minimum}, got {number}')
        return number
    return integer


def main():
    parser = argparse.ArgumentParser(description='Generate text with a Markov chain.')
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--espn', nargs=2, metavar=('ID', 'SLUG'),
                        help='ESPN NBA story id and slug, e.g. 12345678 some-headline')
    source.add_argument('--file', help='Path to a plain-text file to train on')
    parser.add_argument('-n', '--sentences', type=int_at_least(0), default=5)
    parser.add_argument('--max-words', type=int_at_least(1), default=30)
    parser.add_argument('--seed', type=int)
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)
    try:
        ensure_nltk_data()
    except LookupError:
        parser.error('NLTK tokenizer data "punkt_tab" is missing and could not be downloaded. '
                     'Connect to the internet and run: python -m nltk.downloader punkt_tab')

    if args.espn:
        text = get_article(*args.espn)
    else:
        with open(args.file, encoding='utf-8') as f:
            text = f.read()
    if not text.strip():
        parser.error('No text found in source.')

    states = build_model(text)
    # blank sentences only contribute <start> -> <end>
    if set(states.get('<start>', [])) <= {'<end>'}:
        parser.error('No usable words found in source.')
    for _ in range(args.sentences):
        print(generate_sentence(states, args.max_words))


if __name__ == '__main__':
    main()
