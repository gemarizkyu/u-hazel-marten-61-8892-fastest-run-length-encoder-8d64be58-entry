"""Fastest run-length encoder: SWAR over one big integer.

The whole line is loaded as a little-endian integer, so byte i
of the integer is letter i of the input.  Every step below is
a whole-integer operation in C, working on all positions at
once instead of looping over letters in Python:

* xor with the integer shifted by one byte marks every
  position whose letter differs from the previous one;
* folding each xor byte down to its low bit gives a boundary
  bit per byte (1 at the first letter of each run);
* the repeat bits (boundary bits flipped) are shifted and
  ANDed together to count, per byte, how many repeats follow
  each position, in blocks of six so a run of up to 18 is
  counted exactly and anything longer is flagged for a
  fix-up pass over just those few runs;
* masking the original integer with the boundary mask and
  deleting zero bytes leaves the run letters, and the same
  trick on the count integer leaves the run lengths;
* tens and ones digits come from 256-byte translate tables,
  interleaved with the letters by slice assignment, and a
  final zero-byte deletion drops the tens placeholder of
  one-digit counts.

No imports beyond os (for the /input and /output folders),
no randomness, no clock: the same input always writes the
same output.
"""

import os

# Digit tables: a count byte v becomes its tens digit byte
# (zero, deleted later, when v < 10) and its ones digit byte.
TENS = bytes(48 + v // 10 if v >= 10 else 0 for v in range(256))
ONES = bytes(48 + v % 10 for v in range(256))


def encode(data):
    """Return the run-length encoding of lowercase bytes."""
    n = len(data)
    if n == 0:
        return b""
    x = int.from_bytes(data, "little")
    # Byte i of d is data[i] ^ data[i-1] (data[0] for i = 0),
    # so it is zero exactly where a letter repeats.
    d = x ^ (x << 8)
    ones = int.from_bytes(b"\x01" * n, "little")
    # Fold each byte's bits into its low bit: boundary bit.
    d = (d | (d >> 4)) & (ones * 15)
    d = (d | (d >> 2)) & (ones * 3)
    boundary = (d | (d >> 1)) & ones
    repeat = ones ^ boundary
    # s has bit i set when the next letter repeats this one.
    s = repeat >> 8
    if not s:
        # Every run has length 1: interleave letters and "1".
        out = bytearray(n * 2)
        out[0::2] = data
        out[1::2] = b"1" * n
        return bytes(out)
    # a counts, per byte, the repeats in the next six places:
    # s_k (next k letters all repeat) summed for k = 1..6.
    a = 0
    complete = False
    for k in range(6):
        if not s:
            break
        a += s
        if k == 5:
            complete = True
            break
        s &= s >> 8
    total = a
    long_s = 0
    if complete and s:
        # s is s_6.  Runs reaching past six add the block
        # count six places ahead, masked to where s_6 holds;
        # likewise past twelve.  Counts cap at 18 repeats
        # (length 19); longer runs are flagged in long_s.
        mask = s | (s << 1)
        mask |= mask << 1
        total += mask & (a >> 48)
        s12 = s & (s >> 48)
        if s12:
            mask = s12 | (s12 << 1)
            mask |= mask << 1
            total += mask & (a >> 96)
            long_s = s12 & (s12 >> 48)
    count = boundary + total
    # Expand boundary bits to 0xFF bytes, then keep only the
    # run-start letters and counts; deleting zero bytes
    # compacts both to one entry per run.
    bmask = boundary | (boundary << 1)
    bmask |= bmask << 2
    bmask |= bmask << 4
    letters = (x & bmask).to_bytes(n, "little")
    letters = letters.translate(None, delete=b"\x00")
    counts = (count & bmask).to_bytes(n, "little")
    counts = counts.translate(None, delete=b"\x00")
    runs = len(letters)
    out = bytearray(runs * 3)
    out[0::3] = letters
    out[1::3] = counts.translate(TENS)
    out[2::3] = counts.translate(ONES)
    return finish(out, long_s, boundary, repeat, n)


def finish(out, long_s, boundary, repeat, n):
    """Fix counts of runs longer than 19, then drop padding.

    out holds three bytes per run (letter, tens, ones) with
    a zero tens byte for one-digit counts.  A long run's
    capped count of 19 sits in its tens/ones slots; splice
    the true decimal length over those two slots, last run
    first so earlier offsets stay valid, then delete every
    zero padding byte in one C pass.
    """
    if long_s:
        long_mask = (long_s & boundary).to_bytes(n, "little")
        if b"\x01" in long_mask:
            repeat_bytes = repeat.to_bytes(n, "little")
            boundary_bytes = boundary.to_bytes(n, "little")
            starts = []
            pos = long_mask.find(b"\x01")
            while pos >= 0:
                starts.append(pos)
                pos = long_mask.find(b"\x01", pos + 1)
            # Run index of each long start: boundaries up to
            # and including it, counted segment by segment.
            indexes = []
            prev = 0
            seen = 0
            for pos in starts:
                seen += boundary_bytes.count(b"\x01", prev, pos + 1)
                indexes.append(seen - 1)
                prev = pos + 1
            for pos, run_index in zip(reversed(starts),
                                      reversed(indexes)):
                # The run ends where the repeat bits stop.
                end = repeat_bytes.find(b"\x00", pos + 1)
                length = (n if end < 0 else end) - pos
                slot = run_index * 3 + 1
                out[slot:slot + 2] = str(length).encode()
    return bytes(out).translate(None, delete=b"\x00")


def main():
    """Encode the one /input file into /output, same id."""
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as handle:
        data = handle.read().rstrip(b"\r\n")
    result = encode(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name
    with open("/output/" + out_name, "wb") as handle:
        handle.write(result + b"\n")


if __name__ == "__main__":
    main()
