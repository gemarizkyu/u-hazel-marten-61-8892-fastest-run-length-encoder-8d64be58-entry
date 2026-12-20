# Fastest Run-Length Encoder

[![make.fun · u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/gemarizkyu/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58-entry/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/gemarizkyu/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58-entry/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Reads one line of lowercase letters from `/input/<id>.in`
and writes its run-length encoding to `/output/<id>.out`:
`aaabbc` becomes `a3b2c1`, a single letter still gets its
count, and a 900,000-letter run writes its full length.

Instead of looping over letters in Python, `main.py` loads
the whole line as one little-endian big integer and does
SWAR (SIMD within a register) arithmetic on it: an xor
against the shifted integer marks run boundaries, repeat
bits are shifted and ANDed in blocks of six to count every
run at once, and masking plus zero-byte deletion compacts
the run letters and lengths. Digit bytes come from
translate tables interleaved by slice assignment. Runs
longer than 19 are flagged by the counting pass and fixed
up individually. Standard library only, deterministic.

## Run it

The grader runs `python3 -P -s main.py` with the test file
in `/input` and collects `/output`. Locally, the encoder
can be imported and checked directly:

```sh
python3 -c "from main import encode; print(encode(b'aaabbc'))"
# b'a3b2c1'
```

Local timing on the shapes the brief describes (alternating
letters, random two-letter and 26-letter lines, many short
runs with a few very long ones) put this encoder roughly
twice as fast as a tight per-letter Python loop, with the
all-single-run lines fastest of all thanks to the early
interleave path.

## License

MIT — see `LICENSE`.

---

<sub>Entered on [make.fun](https://make.fun/r/yyra59b6?ref=yyra59b6)</sub>
