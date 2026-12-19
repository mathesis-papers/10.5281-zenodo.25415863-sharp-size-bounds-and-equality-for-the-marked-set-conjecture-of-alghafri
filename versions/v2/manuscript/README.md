# Sharp size bounds and equality for the marked-set conjecture of Alghafri and Dossou-Olory

Build with Tectonic 0.17.0 (`tectonic note.tex`) or run `pdflatex note.tex`
twice. The bibliography is in `note.tex`.

Run `python3 verify.py` and `python3 check_pairs.py` (Python 3.10 or newer).
The first script enumerates all labeled 2-connected simple graphs of orders
3–5 and every nonempty marked set, including the equality criterion for
at least half the vertices marked. It checks one balanced cycle placement
for every order and mark count at orders 3–12. The second script checks
every multiset of zero, one or two vertex pairs on those orders 3–5 and
tests the cycle construction for all mark counts and zero through k pairs
on cycles of order k = 3–12. Both count connected complements by vertex-set
enumeration and graph traversal. The exact counts appear in `verification.txt`.

Theorem 1 gives a written proof of the sharp size bounds with pair constraints.
Corollary 2 gives the total count. Theorem 3 characterizes equality by the
path components formed by admissible pairs. Corollary 4 treats weighted blocks.
The Lean declaration
[`MarkedConnected.conjecture51`](https://github.com/the-omega-institute/trureturing/blob/9d2636e59eab5299077dea39f94d04b45c3b470f/D5/S3/Combinatorics/Graph/MarkedConnected/Conjecture51.lean#L269)
proves the original total-count inequality. The AFTD declarations linked in
the paper also give the size bounds without prescribed pairs. The second
script checks Theorem 3 by reconstructing all path intervals when the number
of admissible pairs is minimal and comparing them with the enumerated sets.
Run both scripts with assertions enabled.

Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
