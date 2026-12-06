# Emotify

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Emotify is a small command-line tool that estimates the **emotional tone** of a
piece of English text: **joy, sadness, anger, anxiety** or **neutral**.

It works offline with a built-in word list (a *lexicon*). No API keys, no
internet, no machine-learning model and no dependencies: just Python 3 and its
standard library.

It is handy for a quick look at journal entries, chat messages, feedback forms
or your own writing, and it is small enough to read in one sitting if you want
to learn how lexicon-based text analysis works.

## Requirements

- Python 3.8 or newer. Nothing to install.

## Usage

```bash
git clone https://github.com/Radz91/emotify.git
cd emotify

python emotify.py "some text"          # analyze text given as arguments
python emotify.py --file notes.txt     # analyze a UTF-8 text file
cat notes.txt | python emotify.py      # read from stdin (no arguments)
python emotify.py --json "some text"   # machine-readable output
```

### Example 1: a sentence

```
$ python emotify.py "I am so happy today, but a little worried about tomorrow"
Dominant emotion: joy / anxiety  (tie)

  joy      ####################   1  ( 50.0%)
  sadness                         0  (  0.0%)
  anger                           0  (  0.0%)
  anxiety  ####################   1  ( 50.0%)
  neutral                         0  (  0.0%)

Matched words: happy (joy), worried (anxiety)
Words analyzed: 11
```

### Example 2: a file

[`examples/journal.txt`](examples/journal.txt) is a short journal entry:

```
$ python emotify.py --file examples/journal.txt
Dominant emotion: anger / anxiety  (tie)

  joy      #############          2  ( 22.2%)
  sadness  #######                1  ( 11.1%)
  anger    ####################   3  ( 33.3%)
  anxiety  ####################   3  ( 33.3%)
  neutral                         0  (  0.0%)

Matched words: missed (sadness), annoyed (anger), frustrated (anger), stupid (anger), laughed (joy), grateful (joy), deadline (anxiety), nervous (anxiety), worried (anxiety)
Words analyzed: 57
```

### Example 3: stdin and negation

```
$ echo "I am not happy. Honestly I feel lonely and a bit lost." | python emotify.py
Dominant emotion: sadness

  joy                             0  (  0.0%)
  sadness  ####################   2  (100.0%)
  anger                           0  (  0.0%)
  anxiety                         0  (  0.0%)
  neutral                         0  (  0.0%)

Matched words: lonely (sadness), lost (sadness)
Negated (ignored): happy (joy)
Words analyzed: 12
```

**Reading the output:** the number is how many words of that emotion were
found; the percentage is that count's share of all matched words; the bar is
scaled to the highest count. With `--json` you get the same data (scores,
shares, dominant emotions, matched and negated words) as JSON.

## How it works

1. The text is lowercased and split into clauses at punctuation
   (`. , ; : ! ?` and line breaks), then into words.
2. Each word is looked up in [`lexicon.py`](lexicon.py), which holds 40+ words
   for each of the five emotions. If a word is not found as written, a few
   common suffixes are stripped and the lookup is retried
   (`loves` -> `love`, `enjoying` -> `enjoy`, `madly` -> `mad`).
3. **Negation:** an emotion word that comes up to 3 words after a negation
   (`not`, `no`, `never`, `don't`, `can't`, ...) in the same clause is not
   counted and is listed as "negated" instead. So `not happy` and
   `don't feel very sad` count nothing, while in `Not bad. I am happy.` the
   word `happy` still counts.
4. Matches are counted per emotion. The **dominant emotion** is the one among
   joy, sadness, anger and anxiety with the highest count; when several share
   the top count, all of them are shown as a tie. If no emotional word is found
   at all, the tone is **neutral**. Neutral words (`okay`, `normal`,
   `routine`, ...) are counted and shown, but they never outweigh an emotional
   word.

## Limitations

Emotify is a word counter, not a language model. Please read its output as a
rough hint, not a diagnosis.

- **No real understanding of context.** Sarcasm ("oh great, another Monday"),
  irony, idioms and quotes are taken literally.
- **Ambiguous words** count the same way every time: "I *missed* the bus" counts
  as sadness, "a *great* deal" as joy.
- **Negation is simple.** A negated word is just ignored rather than turned into
  the opposite emotion, and only a fixed window of 3 words is checked. "I can't
  stop smiling" is (wrongly) treated as negated.
- **No intensity.** "a little worried" and "extremely worried" score the same.
  Every matched word counts as 1.
- **English only**, and the suffix stripping is a rough heuristic, not a real
  stemmer.
- Results depend entirely on the word list, which is small and hand-made.

## Running the tests

```bash
python -m unittest discover -s tests
```

## Contributing

Contributions are welcome, especially to the word list.

- **Add words:** edit [`lexicon.py`](lexicon.py). Use lowercase single words,
  keep each word in only one emotion, and avoid words that are usually not
  emotional. The tests check all of this.
- **Improve the analysis:** better negation, intensifiers ("very", "extremely"),
  new emotions, or other languages. Please add a test in
  [`tests/test_emotify.py`](tests/test_emotify.py) for any behaviour you change.
- Keep the project dependency-free (standard library only).

To contribute: fork the repository, create a branch, make your change, run the
tests, and open a pull request describing what you changed and why. Bug reports
and ideas are welcome as issues too.

## License

[MIT](LICENSE) (c) 2026 Radz91
