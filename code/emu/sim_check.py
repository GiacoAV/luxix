#!/usr/bin/env python3
"""sim_check.py - offline invariant check for the capture-path skeleton (GX9 / MC282). Pure Python, no deps.

The maintainer develops this bug against a simulator, because the saved-photo symptom is hard to reproduce by
hand. This tiny harness teaches the ONE invariant that would have caught the freeze early, so you can test a
candidate fix offline before you ever touch a camera. It does not ship the real simulators (those model the
firmware in Unicorn and live in the private repo); it models just the invariant, in plain Python.

THE FREEZE INVARIANT: for the stills unit, the change-detection signature at request+0xb70 must CHANGE when the
selected film changes. If it stays constant across a switch, the committer sees the LUT as "clean" and never
re-uploads it, so saved photos keep the first film (exactly the open bug). Live view (unit 0) must be untouched.

Mirror your C `cap_hook` logic in `candidate_signature()` below, then run:  python3 sim_check.py
"""

# ---- EDIT THIS to mirror your hook_skeleton.c cap_hook signature logic -------------------------------------
def candidate_signature(film_id: int) -> bytes:
    """Return the 8-byte signature your hook would write at request+0xb70 for the given selected film.

    Replace the body so the result DEPENDS on film_id (e.g. a per-film serial). The default below is the BUG:
    a constant signature. Running this file unedited shows the check correctly FAILING.
    """
    serial = 1  # BUG: constant for every film. Make this depend on film_id (a monotonic per-film serial).
    return bytes([serial & 0xff, (serial >> 8) & 0xff, (serial >> 16) & 0xff, ord('L'),
                  0x00, 0x58, 0x33, 0x4c])
# -----------------------------------------------------------------------------------------------------------


def check():
    # A film switch A -> B -> A: every switch must change the signature.
    films = [10, 27, 10, 42]
    sigs = [candidate_signature(f) for f in films]
    switches_ok = all(sigs[i] != sigs[i + 1] for i in range(len(films) - 1) if films[i] != films[i + 1])

    # Negative control: two captures of the SAME film must be identical (deterministic, no false re-upload).
    stable_ok = candidate_signature(10) == candidate_signature(10)

    # Layout sanity: the GX80 sig_write magic the committer looks for ('L' at +3, 0x4c33 at +6).
    s = candidate_signature(10)
    layout_ok = len(s) == 8 and s[3] == ord('L') and s[6] == 0x33 and s[7] == 0x4c

    ok = switches_ok and stable_ok and layout_ok
    print(f"  switch_changes_signature = {switches_ok}")
    print(f"  same_film_is_stable      = {stable_ok}")
    print(f"  sig_layout_ok            = {layout_ok}")
    print("RESULT:", "PASS - a film switch re-uploads; the saved photo would follow the film." if ok
          else "FAIL - signature does not change on a switch (the freeze). Make it depend on the film.")
    return ok


if __name__ == "__main__":
    import sys
    sys.exit(0 if check() else 1)
