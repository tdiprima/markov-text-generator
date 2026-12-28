# How the Markov Text Generator Works

Give it a basketball article or a novel, and it’ll spit out text that sounds like it came from the same place. Sometimes it nails a sentence. Sometimes the Comets grab the same points four times in a row.

Both scripts use a **Markov chain**. The rule is simple: look at the word or phrase you’re on, check what followed it in the original text, then randomly pick one of those options. Whatever you picked becomes your new starting point. The script only uses the current word or phrase to make that next choice.

| Script | What it reads | What it generates |
|---|---|---|
| `espn-nba-markov/markov.py` | An ESPN NBA article or a local text file | Short sentences, one word at a time |
| `gutenberg-ngram-markov/ngram_markov.py` | A Project Gutenberg book or a local text file | One long chunk of text, three words at a time by default |

The scripts run independently. Both rebuild their lookup table each time. The book script caches the downloaded text so it can skip the download next time.

## The basketball script, one word at a time

1. **Get the text.** Use `--file` for a local file or `--espn ID SLUG` for an ESPN story. For ESPN, the script strips out page clutter like ads, sidebars, and share buttons and keeps the paragraph text. It stops with an error if the source is empty or has no usable words.
2. **Clean it up.** The script expands `No.` and `doesn't`, removes possessive `'s`, lowercases the text, and turns newlines, commas, and hyphens into spaces. It swaps prices, decimals, and whole numbers for placeholders, in that order. So `$1.25`, `$20` and `$1,200.50` each become `<price>` after tokenizing, and `112-108` becomes two `<integer>` tokens. It lowercases before adding the temporary uppercase placeholders so regular words stay distinct from them.
3. **Mark the sentence boundaries.** NLTK splits the text into sentences and words. The script drops the final period and adds `<start>` and `<end>` so it can learn how sentences begin and finish.
4. **Make a list of what comes next.** If `the` was followed by `comets` three times out of nine, `comets` gets three slots in that list. A random pick from the nine slots gives it a one-in-three chance.
5. **Write a sentence.** Pick an opener from the `<start>` list and keep picking followers. Stop at `<end>` or the word cap. The script capitalizes the first word and adds a period. By default, it makes five sentences (`-n`) with a cap of 30 words each (`--max-words`).

### What that looks like

From the `espn-nba-markov` folder, run:

```bash
python markov.py --file sample.txt -n 3 --seed 7
```

The sentence “The team signed a guard to a $1.25 million deal.” turns into these pieces:

```text
<start> the team signed a guard to a <price> million deal <end>
```

In the full sample, `a` can lead to either `guard` or `<price>`. Every time the script hits `a`, it rolls again. That’s how this run gets “to a guard to a guard to a <price> million deal.” The word cap keeps a loop like that from going forever. The same run also prints “The team signed a guard to a <price> million deal.” Sometimes the random choices replay a whole sentence.

## The book script, a few words at a time

1. **Get the text.** With `--file`, it reads your file. Otherwise, it downloads *Pride and Prejudice* by default and saves it as `pride_and_prejudice.txt` next to the script. A custom `--url` gets a separate `corpus_<hash>.txt` cache.
2. **Turn it into one long word list.** It skips blank lines, trims whitespace, and stops reading at a line that’s exactly `----------`. If that line never appears, Gutenberg’s boilerplate can end up in the mix. It keeps capitalization, digits, and underscores, and drops punctuation. So `The` and `the` count separately, and `don't` becomes `don` and `t`.
3. **Track which phrases follow each other.** An **n-gram** is a chunk of *n* words. With the default of three, the script records that `it is a` can lead to `truth universally acknowledged`. Then it slides over one word and records another pair. It converts the counts for each phrase into odds. Near the end of the source, the next chunk can be shorter than three words. If there’s too little text to build the table, it exits with an error.
4. **Write the story.** Start from a random phrase or use `--start` to give it an exact phrase from the table. Pick the next phrase using the recorded odds, append it, then repeat from there. It stops at a dead end or after `--limit` hops (100 by default). That’s roughly 300 words if it keeps going for the full run. It also prints the input line count, word count, and number of phrases in the table before the story.

## A couple of practical details

- Both scripts accept `--seed`. Use the same seed, input, and settings to replay the same output.
- Both use `requests` for downloads and Python’s `random` for picking what comes next. The ESPN script uses BeautifulSoup to parse the page and NLTK to split text. It downloads the NLTK tokenizer data if it’s missing. Both folders use `pytest` for tests.

The book script carries over bigger chunks, so it can sound more natural for longer. Both can veer into nonsense because each choice is based on a tiny slice of text. By the time the basketball script gets back to `a`, it has already forgotten the guard it just signed.

<br>
