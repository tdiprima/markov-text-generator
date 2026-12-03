# How This System Works

## 1. What It Does

This repo holds two small, separate command-line tools. Both do the same trick: read real text, record which words tend to follow which, then write new text by following those records at random.

**Input → What the system does → Final output**

| Tool | Input | What it does | Output |
|------|-------|--------------|--------|
| `espn-nba-markov/markov.py` | An ESPN NBA article (scraped) or a local text file | Learns which single word follows each single word | A few fake sentences |
| `gutenberg-ngram-markov/ngram_markov.py` | A novel from Project Gutenberg (default: *Pride and Prejudice*) or a local text file | Learns which 3-word phrase follows each 3-word phrase | One long run of fake "story" text |

The technique is called a **Markov chain**: a model where the next step depends only on where you are now, not on how you got there. Here, "where you are now" is the current word (tool 1) or the current phrase (tool 2).

The two tools share no code. They are two takes on the same idea.

## 2. The Whole Process in 60 Seconds

Both tools follow the same five steps:

1. **Get the text.** Download it or read it from disk.
2. **Clean it.** Strip out what would confuse the model.
3. **Chop it into pieces.** Words, grouped into sentences (tool 1) or into fixed-size phrases (tool 2).
4. **Build the lookup table.** For every piece, record what came right after it in the source.
5. **Walk the table at random.** Pick a start, look up what can follow, pick one, repeat. Print the result.

```
   ESPN article / text file / Gutenberg novel
                    |
                    v
            [ 1. Get the text ]
                    |
                    v
            [ 2. Clean it     ]
                    |
                    v
            [ 3. Chop it up   ]   words + sentence markers  (tool 1)
                    |             n-word phrases            (tool 2)
                    v
            [ 4. Build table  ]   "after X, I have seen Y, Y, Z"
                    |
                    v
            [ 5. Random walk  ]   start -> next -> next -> ... -> stop
                    |
                    v
              Generated text
```

Nothing is saved between runs. The table is rebuilt from the text every time.

## 3. The Major Jobs

### Job 1: Get the Text

**What happens.** The tool loads the text it will learn from.

**Why.** The model knows nothing on its own. Everything it can ever write comes from this text.

**How, in the word-level tool.** You must choose one source:

- `--file`: read a local text file as-is.
- `--espn ID SLUG`: fetch that story's page from `espn.com`. A web page is mostly not article, so the tool deletes the parts that are noise: social-share lists, the byline block, sidebars, ad containers, figures and the cookie banner. Links are flattened to their plain text. What is left in the paragraph tags is joined into one block of text.

If the source turns out to be empty, the tool stops with an error.

**How, in the n-gram tool.** With `--file` it reads your file. Otherwise it downloads the novel from the given URL and saves it next to the script as `pride_and_prejudice.txt`. On later runs it sees that file and skips the download. A different `--url` gets its own cache file (`corpus_<hash>.txt`), so each corpus is downloaded once and never mixed up with another.

**What comes out.** Raw text. It goes to cleaning.

### Job 2: Clean the Text

**What happens.** The text is simplified so that things which mean the same get counted as the same.

**Why.** The table in Job 4 works by exact match. `The` and `the` would be two different entries. Every distinct number (`31`, `28`, `112`) would be its own entry seen exactly once, which teaches the model nothing. Cleaning merges these.

**How, in the word-level tool.** A fixed sequence of text replacements, in this order:

1. ` No. ` becomes ` Number ` (so that period is not mistaken for a sentence end).
2. `doesn't` becomes `does not`.
3. `'s` is deleted (`Comets's` becomes `Comets`).
4. Everything is lowercased.
5. Newlines and commas become spaces.
6. Numbers become placeholders: `$1.25` becomes `PRICE`, `45.5` becomes `FLOAT`, `31` becomes `INTEGER`.
7. Hyphens become spaces.

Two ordering details matter:

- Prices are replaced before decimals, and decimals before whole numbers. Otherwise `$1.25` would be chewed up as two integers.
- Lowercasing happens *before* placeholders are inserted. The placeholders are uppercase, so they cannot collide with a real word in the text.

A score like `112-108` ends up as two `INTEGER` placeholders, because the digits are replaced first and the hyphen is removed after.

**How, in the n-gram tool.** Much lighter. It drops blank lines and trims whitespace. It also stops reading if it hits a line that is exactly `----------`. Whether the Gutenberg file contains such a line cannot be determined from the code; if it does not, the whole file is used, including Gutenberg's own header and license text. Case is kept, so `The` and `the` are different words here.

**What comes out.** Tool 1: one long cleaned string. Tool 2: a list of non-empty lines.

### Job 3: Chop the Text into Pieces

**What happens.** The cleaned text is split into the units the model will reason about.

**Why.** A Markov chain needs discrete "states" to move between. This job decides what a state is.

**How, in the word-level tool.** The NLTK library splits the text into sentences, then splits each sentence into words. The final period is removed. Each sentence is wrapped in two special markers: `<start>` at the front and `<end>` at the back. The uppercase placeholders are swapped for their final form here (`PRICE` becomes `<price>`).

The markers are the key design choice. Thanks to them, the model learns which words *begin* sentences and which words *finish* them, the same way it learns everything else.

Example of one sentence after this job:

```
['<start>', 'the', 'team', 'signed', 'a', 'guard', 'to', 'a', '<price>', 'million', 'deal', '<end>']
```

**How, in the n-gram tool.** A simple pattern pulls out every run of letters, digits and underscores. Punctuation is thrown away. There are no sentences at all: the whole book becomes one flat list of words. A side effect is that `don't` becomes two words, `don` and `t`.

**What comes out.** Tool 1: a list of marked-up word lists, one per sentence. Tool 2: one long word list.

### Job 4: Build the Lookup Table (the Model)

This is the "learning". There is no math beyond counting.

**What happens.** The tool walks through the pieces and records, for each one, what came next.

**Why.** This table *is* the model. Generation in Job 5 does nothing but read from it.

**How, in the word-level tool.** For each pair of neighbouring words in each sentence, the second word is appended to the first word's list. Duplicates are kept on purpose. From the sample file, the entry for `the` looks like this:

```
'the' -> ['comets', 'foxes', 'foxes', 'field', 'comets', 'team', 'streak', 'comets', 'pilots']
```

`comets` appears three times out of nine, so picking uniformly at random from this list picks `comets` one time in three. The repeats are the probabilities. Nothing is ever divided.

The entry for `<start>` lists every word that opened a sentence. Any word that ended a sentence has `<end>` in its list.

**How, in the n-gram tool.** A state is a phrase of *n* words (default 3). The tool slides a window over the word list one word at a time. At each position, the current state is the *n* words under the window and the next state is the *n* words right after it. It counts how often each next-phrase follows each current-phrase.

```
words:  it  is  a  truth  universally  acknowledged  that ...
        \_______/  \______________________________/
        current state         next state
```

When counting is done, each count is divided by the total for that state. A phrase seen three times, followed by three different phrases, gets `1/3` for each. Unlike tool 1, this tool stores real probabilities.

Near the very end of the text there are fewer than *n* words left, so the last few "next states" are shorter than *n* words.

If the text is too short to form even one state, the tool stops with an error.

**What comes out.** A dictionary. Tool 1: word to list-of-followers. Tool 2: phrase to `{next phrase: probability}`.

### Job 5: Generate Text by Random Walk

**What happens.** The tool starts somewhere in the table and repeatedly hops to a follower chosen at random.

**Why.** This is the payoff: new text that reuses the source's local word patterns.

**How, in the word-level tool.** For each sentence requested (`-n`, default 5):

1. Pick a random word from the `<start>` list.
2. Add it to the sentence. Pick a random word from *its* list. Repeat.
3. Stop when the pick is `<end>`, or when the sentence reaches `--max-words` (default 30).
4. Capitalise the first word, add a period, print.

There are no dead ends: every word in the source was followed by something, even if only `<end>`. The word cap exists because the walk can loop (`... and grabbed <integer> points and grabbed <integer> points ...`).

**How, in the n-gram tool.** One story per run:

1. Start from `--start` if given (it must be an exact phrase in the table, or the tool errors out). Otherwise pick a random state.
2. Look up the current phrase. Pick one of its next-phrases, weighted by probability.
3. Append it and make it the current phrase. Repeat up to `--limit` times (default 100).
4. Stop early if the current phrase has no entry in the table (a dead end, which happens at the end of the source text).

Each hop adds a whole *n*-word phrase, so the default output is about 300 words. The tool also prints the line count, word count and number of states before the story.

**Repeatable output.** Both tools accept `--seed`. The same seed with the same text gives the same output.

**What comes out.** Printed text. The run ends.

## 4. How the Pieces Work Together

Each job feeds the next and nothing loops back:

- **Get → Clean.** Raw text in, simplified text out.
- **Clean → Chop.** Cleaning decides what counts as "the same word". Chopping decides what a "state" is. Together they define the vocabulary.
- **Chop → Build.** The order of the pieces is the only information the model uses. Whatever sat next to each other in the pieces becomes a link in the table.
- **Build → Generate.** The generator can only ever emit a piece that exists in the table, and only after a piece it really followed in the source.

That last point explains the output. Every neighbouring pair in the generated text is copied from the source. The text reads fine locally and drifts into nonsense globally, because the model only remembers one step back.

The main difference between the tools is how big that "one step" is:

| | Word-level tool | N-gram tool |
|---|---|---|
| State | 1 word | *n* words (default 3) |
| Table stores | Lists with repeats | Real probabilities |
| Sentence aware | Yes (`<start>` / `<end>`) | No |
| Numbers | Replaced with placeholders | Kept as-is |
| Case | Lowercased | Kept |
| Stops when | `<end>` or word cap | Hop limit or dead end |
| Result | More random, short sentences | More coherent, copies longer runs of the source |

## 5. Important External Pieces

- **ESPN (`espn.com`).** Optional article source for the word-level tool. Fetched with a browser-like user agent and a 15-second timeout.
- **Project Gutenberg.** Default source for the n-gram tool. Fetched once, then cached on disk.
- **`requests`.** Does the HTTP downloads in both tools.
- **BeautifulSoup (`beautifulsoup4`).** Parses the ESPN page so the junk can be removed and the paragraphs pulled out.
- **NLTK.** Splits text into sentences and words in the word-level tool. It needs a small tokenizer data pack (`punkt`), which the tool downloads on first run if it is missing.
- **Python's `random` module.** Makes every choice during generation.
- **`pytest`.** Runs the small tests in each folder.

There is no database, no API key and no machine-learning model.

## 6. End-to-End Example

Using the word-level tool on the included `sample.txt`:

```
python markov.py --file sample.txt -n 3 --seed 7
```

**Job 1, get.** The file is read. Two of its eight sentences:

```
The Comets have now won 5 straight games. The team signed a guard to a $1.25 million deal.
```

**Job 2, clean.** Lowercased, numbers swapped out:

```
the comets have now won  INTEGER  straight games. the team signed a guard to a  PRICE  million deal.
```

**Job 3, chop.** Split into sentences, then words, with markers:

```
['<start>', 'the', 'comets', 'have', 'now', 'won', '<integer>', 'straight', 'games', '<end>']
['<start>', 'the', 'team', 'signed', 'a', 'guard', 'to', 'a', '<price>', 'million', 'deal', '<end>']
```

**Job 4, build.** After all eight sentences, a few entries of the table are:

```
'<start>' -> ['the', 'marcus', 'the', 'theo', 'the', 'the', 'dante', 'the']
'the'     -> ['comets', 'foxes', 'foxes', 'field', 'comets', 'team', 'streak', 'comets', 'pilots']
'a'       -> ['guard', '<price>']
'deal'    -> ['<end>']
```

**Job 5, generate.** One walk goes: `<start>` → `the` → `team` → `signed` → `a` → `guard` → `to` → `a` → `<price>` → `million` → `deal` → `<end>`. At `a`, the coin flip could have gone to `guard` again, which is how loops like "to a guard to a guard" appear.

**Actual output of that command:**

```
The foxes shot <float> percent from the comets play the comets beat the streak to a guard to a guard to a <price> million deal.
The comets have now won <integer> points and grabbed <integer> points and grabbed <integer> points and grabbed <integer> points.
The team signed a guard to a <price> million deal.
```

The third sentence is a straight copy of a source sentence. The first two splice several source sentences together wherever they share a word (`the`, `a`, `<integer>`).

## 7. The Simplest Mental Model

It takes a pile of text, cuts it into small pieces, and writes down, for every piece, the list of pieces that came right after it. To write, it picks a starting piece, looks up that list, picks one at random, and does the same thing again from there until it hits an end marker or a limit.

One tool uses single words as pieces and knows where sentences start and stop. The other uses three-word phrases and just keeps going. Neither understands anything. They only replay "what came next" from the source, one hop at a time.

<br>
