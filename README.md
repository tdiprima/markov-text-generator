# Markov Text Generator

A Python command-line tool that learns word patterns from NBA news articles (or any text file) and writes new, oddly plausible sentences with a Markov chain.

## Why Sports Writing Is Perfect Fodder for a Language Model

Sports coverage repeats itself. "Scored 31 points." "Grabbed 9 rebounds." "Won 5 straight games." Swap in a different team or player and you have most of a recap. That pattern makes it a good way to see the main idea behind language models: next-word prediction. Large models hide that idea behind billions of parameters. This project shows it with a few lines of plain Python that you can read, run and change.

The raw text needs cleanup first. Web pages are full of social buttons, ads, cookie banners and photo captions. Numbers cause trouble too: "31 points" and "28 points" look like different words even though they play the same role. Without cleanup, the chain learns noise instead of structure.

## How It Learns to Write Like a Beat Reporter

1. **Collects the text.** It downloads an ESPN NBA story with `requests` and `BeautifulSoup`, strips out social links, metadata, asides, embedded ads, figures and cookie overlays, and keeps the paragraph text. You can also point it at any local `.txt` file.
2. **Normalizes it.** It lowercases everything, expands forms like "doesn't", drops possessive `'s`, and turns "No." into "Number". Prices, decimals and integers become `<price>`, `<float>` and `<integer>` placeholders, so the model learns that a number goes in a slot, not which number.
3. **Builds the chain.** It splits text into sentences and words with NLTK and wraps each sentence in `<start>` and `<end>` markers. It records every word that follows each word. Repeated pairs appear more than once in the list, so common transitions are more likely to be picked.
4. **Generates sentences.** It starts at `<start>` and keeps picking a random next word until it reaches `<end>` or the word limit. A `--seed` option makes the output repeatable.

The project includes `pytest` tests for number replacement and sentence generation, and it pins exact versions of its dependencies.

## See It in Action

Training text (`espn-nba-markov/sample.txt`):

```text
The Comets beat the Foxes 112-108 on Tuesday night. Marcus Vale scored 31 points and grabbed 9 rebounds.
The Foxes shot 45.5 percent from the field. Theo Brandt led Riverton with 28 points.
The Comets have now won 5 straight games. The team signed a guard to a $1.25 million deal.
Dante Okoro doesn't expect the streak to end soon. The Comets play the Pilots on Friday.
```

Command:

```bash
uv run python espn-nba-markov/markov.py --file espn-nba-markov/sample.txt -n 4 --seed 7
```

Output:

```text
The foxes shot <float> percent from the comets play the comets beat the streak to a guard to a guard to a <price> million deal.
The comets have now won <integer> points and grabbed <integer> points and grabbed <integer> points and grabbed <integer> points.
The team signed a guard to a <price> million deal.
The foxes <integer> points.
```

Each sentence follows real word-to-word transitions from the source. Some come out clean ("The team signed a guard to a `<price>` million deal."). Others drift into loops, which is the classic trait of a first-order Markov chain.

## Second Generator: N-gram Chain on a Novel

`gutenberg-ngram-markov/ngram_markov.py` takes a different approach. It downloads Jane Austen's *Pride and Prejudice* from Project Gutenberg (cached next to the script), splits it into words, and uses 3-word phrases as states. Each state maps to the next 3-word phrase with a probability of count / total, and generation samples with `random.choices`.

```bash
uv run python gutenberg-ngram-markov/ngram_markov.py --limit 50 --seed 1
uv run python gutenberg-ngram-markov/ngram_markov.py --file some-book.txt --n-gram 2
```

| Flag | Default | Description |
|------|---------|-------------|
| `--file PATH` | | Train on a local text file instead of downloading |
| `--url URL` | Gutenberg *Pride and Prejudice* | Corpus to download |
| `--n-gram` | `3` | Words per state |
| `--limit` | `100` | Number of transitions to sample |
| `--start` | random | Starting phrase; must be a state in the model |
| `--seed` | none | Random seed for repeatable output |

## Getting Started

**Requirements:** Python 3.13+ and [uv](https://docs.astral.sh/uv/).

Install dependencies:

```bash
uv sync
```

The NLTK `punkt` tokenizer data downloads on the first run if it is missing.

Generate from a local text file:

```bash
uv run python espn-nba-markov/markov.py --file espn-nba-markov/sample.txt
```

Generate from an ESPN NBA story (pass the story ID and URL slug from `espn.com/nba/story/_/id/<ID>/<SLUG>`):

```bash
uv run python espn-nba-markov/markov.py --espn 12345678 some-headline
```

Options:

| Flag | Default | Description |
|------|---------|-------------|
| `--file PATH` | | Train on a plain-text file |
| `--espn ID SLUG` | | Train on an ESPN NBA article |
| `-n`, `--sentences` | `5` | Number of sentences to generate |
| `--max-words` | `30` | Maximum words per sentence |
| `--seed` | none | Random seed for repeatable output |

Use either `--file` or `--espn`, not both.

Run the tests:

```bash
uv run pytest
```

<br>
