# Markov Text Generator

> [!NOTE]
> This is a personal sandbox project built for my own use and exploration.

Two small Python tools that learn how words follow one another in real text, then write new text in the same style.

## Why Language Models Feel Like Magic 🪄 

Modern text generators can seem like black boxes. Under the hood, the core idea is old and simple: guess the next word from the words before it. Most explanations of that idea stay abstract. You read about transition probabilities but never see a model built from a real sports story or a classic novel and watch it talk.

## Learning Word Patterns From Real Text

This repo builds Markov chains from scratch, using two different approaches:

- **`espn-nba-markov/`** is a first-order, word-level chain. It scrapes an ESPN NBA article or reads a local file. It cleans the text: it lowercases words, expands forms like "doesn't", and swaps prices, decimals and whole numbers for `<price>`, `<float>` and `<integer>` tokens. Then it uses NLTK to split sentences and wraps each one in `<start>`/`<end>` markers. It records every word that follows each word, so common pairs are more likely to be chosen. New sentences come from a random walk from `<start>` to `<end>`.
- **`gutenberg-ngram-markov/`** is an n-gram chain. Each state is a phrase of n words (default 3). It downloads Jane Austen's *Pride and Prejudice* from Project Gutenberg, caches it locally and turns counts into real transition probabilities. Then it samples a "story" with weighted random choices and stops early at dead ends.

Both tools have a command-line interface, a `--seed` flag for repeatable output, and pytest tests.

## See It Write

Trained on the included `sample.txt` (a short fictional game recap):

```bash
$ python markov.py --file sample.txt -n 4 --seed 7
The foxes shot <float> percent from the comets play the comets beat the streak to a guard to a guard to a <price> million deal.
The comets have now won <integer> points and grabbed <integer> points and grabbed <integer> points and grabbed <integer> points.
The team signed a guard to a <price> million deal.
The foxes <integer> points.
```

The sentences sound like sportswriting but mean nothing. Each word was picked only from the words that followed the previous word in the source.

The n-gram version prints line, word and state counts, then the generated story.

## Getting Started

Requires Python 3. Install dependencies:

```bash
pip install nltk requests beautifulsoup4 pytest
```

**Word-level generator** (NLTK tokenizer data downloads on first run):

```bash
cd espn-nba-markov

# Train on a local file
python markov.py --file sample.txt

# Train on an ESPN NBA story (id and URL slug)
python markov.py --espn 12345678 some-headline-slug

# Options
python markov.py --file sample.txt -n 10 --max-words 25 --seed 42
```

| Flag | Default | Meaning |
|------|---------|---------|
| `--file` / `--espn ID SLUG` | required | Text source (choose one) |
| `-n`, `--sentences` | 5 | Sentences to generate (0 or more) |
| `--max-words` | 30 | Word cap per sentence (1 or more) |
| `--seed` | none | Random seed for repeatable output |

**N-gram generator** (downloads *Pride and Prejudice* once, then reuses it):

```bash
cd gutenberg-ngram-markov

python ngram_markov.py
python ngram_markov.py --n-gram 2 --limit 50 --seed 1
python ngram_markov.py --file my_book.txt --start "it is a"
```

| Flag | Default | Meaning |
|------|---------|---------|
| `--file` | none | Local text file (skips download) |
| `--url` | Gutenberg *Pride and Prejudice* | Corpus to download |
| `--n-gram` | 3 | Words per state (1 or more) |
| `--limit` | 100 | Transitions to sample (0 or more) |
| `--start` | random | Starting phrase (must exist in the model) |
| `--seed` | none | Random seed |

**Run tests** from inside each folder:

```bash
pytest
```

<br>
