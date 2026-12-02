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
    document = re.sub(r'[\n,]', ' ', document)
    document = re.sub(r'[$][\d]+[.][\d]+', ' PRICE ', document)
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
    for resource in ('punkt', 'punkt_tab'):
        try:
            nltk.data.find(f'tokenizers/{resource}')
        except LookupError:
            nltk.download(resource, quiet=True)


def main():
    parser = argparse.ArgumentParser(description='Generate text with a Markov chain.')
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--espn', nargs=2, metavar=('ID', 'SLUG'),
                        help='ESPN NBA story id and slug, e.g. 12345678 some-headline')
    source.add_argument('--file', help='Path to a plain-text file to train on')
    parser.add_argument('-n', '--sentences', type=int, default=5)
    parser.add_argument('--max-words', type=int, default=30)
    parser.add_argument('--seed', type=int)
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)
    ensure_nltk_data()

    if args.espn:
        text = get_article(*args.espn)
    else:
        with open(args.file, encoding='utf-8') as f:
            text = f.read()
    if not text.strip():
        parser.error('No text found in source.')

    states = build_model(text)
    for _ in range(args.sentences):
        print(generate_sentence(states, args.max_words))


if __name__ == '__main__':
    main()
