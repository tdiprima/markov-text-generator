# 🎲 Markov Text Generator

**Predict the next word. Embrace the chaos. Repeat.**

Two small Python tools that learn patterns from real writing and remix them into something new. Sometimes it makes sense. Sometimes it absolutely does not. That's the fun part.

> [!NOTE]
> This is my personal sandbox for experimenting, learning, and seeing what happens when probability gets creative.

## 🪄 Language Models, Minus the Mystery

Text generation feels like wizardry until you look under the hood. One classic idea is surprisingly simple: use the words you've already seen to predict what comes next.

Instead of just staring at equations about transition probabilities, we're building Markov chains from scratch and letting them loose on NBA articles and classic literature. No neural networks required. Just patterns, probability, and a little chaos.

## 🧠 Two Models, Two Flavors of Chaos

### 🏀 `espn-nba-markov/` — Sportswriter Energy

A first-order, word-level Markov chain that learns from ESPN NBA articles or local text files.

- Lowercases text and expands contractions like `doesn't`.
- Replaces prices, decimals, and whole numbers with `<price>`, `<float>`, and `<integer>`.
- Uses NLTK to split sentences and adds `<start>` and `<end>` markers.
- Tracks which words follow each word. Frequent pairs get better odds.
- Generates sentences by taking a random walk from `<start>` to `<end>`.

One word of context. Maximum potential for nonsense.

### 📖 `gutenberg-ngram-markov/` — Regency-Era Remix

An n-gram Markov chain that uses phrases of n words as context (three by default).

- Downloads Jane Austen's *Pride and Prejudice* from Project Gutenberg and caches it locally.
- Converts transition counts into probabilities.
- Generates a story using weighted random choices.
- Stops early if it hits a dead end. Even probability has its limits.

Both tools come with a CLI, a `--seed` flag for reproducible chaos, and pytest tests.

## 💀 The Output Is Unhinged

Feed it the included `sample.txt` (a fictional game recap) and watch it cook:

```bash
$ python markov.py --file sample.txt -n 4 --seed 7
The foxes shot <float> percent from the comets play the comets beat the streak to a guard to a guard to a <price> million deal.
The comets have now won <integer> points and grabbed <integer> points and grabbed <integer> points and grabbed <integer> points.
The team signed a guard to a <price> million deal.
The foxes <integer> points.
```

Sports journalism vibes? Absolutely. Coherent basketball analysis? Not even close. Each word was picked only from the words that followed the previous word in the source.

The n-gram version prints line, word and state counts, then the generated story.

## 🚀 Get Up and Running

You need Python 3. Grab the dependencies:

```bash
pip install nltk requests beautifulsoup4 pytest
```

### 🏀 Generate Some Sports Chaos

NLTK tokenizer data downloads on the first run.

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

### 📚 Let Jane Austen Cook

From the repo root, run the following. The book downloads once and is reused.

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

## 🧪 Trust, but Verify

Run tests from inside each folder:

```bash
pytest
```

## ✨ The Takeaway

A little probability goes a surprisingly long way. Generating text that sounds human and actually understanding it are two very different things.

<br>
