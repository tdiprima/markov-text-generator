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

Training text (`sample.txt`):

```text
The Lakers beat the Celtics 112-108 on Tuesday night. LeBron James scored 31 points and grabbed 9 rebounds.
The Celtics shot 45.5 percent from the field. Jayson Tatum led Boston with 28 points.
The Lakers have now won 5 straight games. The team signed a guard to a $1.25 million deal.
Anthony Davis doesn't expect the streak to end soon. The Lakers play the Warriors on Friday.
```

Command:

```bash
uv run python markov.py --file sample.txt -n 4 --seed 7
```

Output:

```text
The celtics shot <float> percent from the lakers play the lakers beat the streak to a guard to a guard to a <price> million deal.
The lakers have now won <integer> points and grabbed <integer> points and grabbed <integer> points and grabbed <integer> points.
The team signed a guard to a <price> million deal.
The celtics <integer> points.
```

Each sentence follows real word-to-word transitions from the source. Some come out clean ("The team signed a guard to a `<price>` million deal."). Others drift into loops, which is the classic trait of a first-order Markov chain.

## Getting Started

**Requirements:** Python 3.13+ and [uv](https://docs.astral.sh/uv/).

Install dependencies:

```bash
uv sync
```

The NLTK `punkt` tokenizer data downloads on the first run if it is missing.

Generate from a local text file:

```bash
uv run python markov.py --file sample.txt
```

Generate from an ESPN NBA story (pass the story ID and URL slug from `espn.com/nba/story/_/id/<ID>/<SLUG>`):

```bash
uv run python markov.py --espn 12345678 some-headline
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
