## All tasks

| | Claude, no skill (published) | Claude, no skill | /narrative | Human code |
|---|---:|---:|---:|---:|
| comment blocks (n=) | 2,962 | 247 | 107 | 21,977 |
| tasks | | 19 | 20 | |
| median words | 22 | 7 [6, 8] | 13 [12, 14] | 9 |
| p90 words | 79 | 16 [14, 19] | 21 [18, 24] | 29 |
| more than one sentence (%) | 41.6 [39.8, 43.4] | 1.6 [0.0, 4.5] | 13.1 [8.0, 20.8] | 14.8 [14.3, 15.3] |
| `, not` contrast | 7.9 [7.0, 8.9] | 0.8 [0.0, 2.9] | 0.0 [0.0, 3.5] | 0.4 [0.4, 0.5] |
| dash (` -- ` or `—`) | 17.5 [16.2, 18.9] | 0.0 [0.0, 1.5] | 0.0 [0.0, 3.5] | 1.0 [0.8, 1.1] |
| absolutes: every, never, whole, exactly | 22.0 [20.6, 23.5] | 9.3 [6.2, 13.6] | 0.9 [0.0, 5.1] | 1.5 [1.4, 1.7] |
| `the one` / `one place` | 2.3 [1.8, 2.9] | 0.0 [0.0, 1.5] | 0.0 [0.0, 3.5] | 0.1 [0.1, 0.2] |
| deliberately, on purpose, by design | 1.9 [1.5, 2.4] | 0.4 [0.0, 2.3] | 0.0 [0.0, 3.5] | 0.1 [0.0, 0.1] |
| `rather than` / `instead of` | 14.0 [12.8, 15.3] | 0.8 [0.0, 2.9] | 0.0 [0.0, 3.5] | 1.1 [0.9, 1.2] |
| `, so` joining clauses | 24.4 [22.9, 26.0] | 4.0 [1.9, 7.3] | 8.4 [3.4, 15.2] | 2.9 [2.7, 3.1] |
| semicolon | 15.7 [14.4, 17.1] | 12.1 [7.0, 18.0] | 1.9 [0.0, 6.6] | 2.3 [2.1, 2.5] |
| `because` | 7.8 [6.9, 8.8] | 0.0 [0.0, 1.5] | 0.0 [0.0, 3.5] | 2.3 [2.1, 2.5] |
| first person: we, our, us, I | 1.0 [0.7, 1.4] | 0.0 [0.0, 1.5] | 0.0 [0.0, 3.5] | 16.4 [15.9, 16.9] |
| TODO, NOTE, FIXME, XXX, HACK | 0.3 [0.2, 0.6] | 0.0 [0.0, 1.5] | 0.0 [0.0, 3.5] | 3.6 [3.3, 3.8] |
| possessive `own` | 7.2 [6.3, 8.2] | 0.8 [0.0, 2.9] | 0.0 [0.0, 3.5] | 0.2 [0.2, 0.3] |
| free modifier |  | 3.2 [1.3, 6.3] | 0.0 [0.0, 3.5] | 1.6 [1.4, 1.7] |
| `it` or `its` after two singular nouns (`NAR022`) |  | 2.8 [1.1, 5.7] | 0.0 [0.0, 3.5] | 5.1 [4.8, 5.4] |
| clause joined by `as` or `, where` (`NAR021`) |  | 0.0 [0.0, 1.5] | 0.0 [0.0, 3.5] | 0.4 [0.3, 0.5] |
| `no`, `nothing` or `none` on a subject or an object (`NAR025`) |  | 4.5 [2.5, 7.8] | 0.0 [0.0, 3.5] | 2.6 [2.4, 2.8] |
| condition as a phrase before a comma (`NAR026`) |  | 0.0 [0.0, 1.5] | 0.0 [0.0, 3.5] | 0.4 [0.3, 0.4] |
| negated verb: `not`, `n't` or `never` on a verb |  | 7.3 [4.3, 11.2] | 9.3 [3.9, 16.4] | 15.7 [15.2, 16.1] |
| sentence without a verb (`NAR029`) |  | 26.3 [19.8, 32.7] | 1.9 [0.0, 6.6] | 11.5 [11.0, 11.9] |
| agent verb on a subject that cannot act, e.g. `the parser knows`, `the dict holds` (`NAR017`) |  | 5.7 [3.4, 9.3] | 0.0 [0.0, 3.5] | 5.6 [5.3, 5.9] |
| passive voice, e.g. `is parsed`, `was built` |  | 9.7 [5.6, 14.1] | 7.5 [3.2, 14.1] | 18.0 [17.5, 18.5] |
| clause joined by a colon |  | 8.1 [5.0, 12.2] | 0.0 [0.0, 3.5] | 6.7 [6.3, 7.0] |

## Tuning tasks P1 to P10 and held-out tasks P11 to P20

| | no skill P1–P10 | no skill P11–P20 | /narrative P1–P10 | /narrative P11–P20 |
|---|---:|---:|---:|---:|
| more than one sentence (%) | 3.1 [0.0, 8.3] | 0.0 [0.0, 3.1] | 14.0 [7.3, 25.3] | 12.0 [4.3, 23.8] |
| `, not` contrast | 0.8 [0.0, 4.3] | 0.8 [0.0, 4.6] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |
| dash (` -- ` or `—`) | 0.0 [0.0, 2.9] | 0.0 [0.0, 3.1] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |
| absolutes: every, never, whole, exactly | 10.2 [5.2, 17.1] | 8.3 [4.6, 14.7] | 1.8 [0.0, 9.3] | 0.0 [0.0, 7.1] |
| `the one` / `one place` | 0.0 [0.0, 2.9] | 0.0 [0.0, 3.1] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |
| deliberately, on purpose, by design | 0.0 [0.0, 2.9] | 0.8 [0.0, 4.6] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |
| `rather than` / `instead of` | 0.8 [0.0, 4.3] | 0.8 [0.0, 4.6] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |
| `, so` joining clauses | 5.5 [2.0, 10.9] | 2.5 [0.0, 7.1] | 7.0 [1.9, 16.7] | 10.0 [0.0, 21.4] |
| semicolon | 15.0 [6.7, 24.0] | 9.2 [3.9, 15.7] | 3.5 [0.0, 11.9] | 0.0 [0.0, 7.1] |
| `because` | 0.0 [0.0, 2.9] | 0.0 [0.0, 3.1] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |
| first person: we, our, us, I | 0.0 [0.0, 2.9] | 0.0 [0.0, 3.1] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |
| TODO, NOTE, FIXME, XXX, HACK | 0.0 [0.0, 2.9] | 0.0 [0.0, 3.1] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |
| possessive `own` | 0.8 [0.0, 4.3] | 0.8 [0.0, 4.6] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |
| free modifier | 3.1 [0.9, 7.8] | 3.3 [0.6, 8.3] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |
| `it` or `its` after two singular nouns (`NAR022`) | 4.7 [2.0, 9.9] | 0.8 [0.0, 4.6] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |
| clause joined by `as` or `, where` (`NAR021`) | 0.0 [0.0, 2.9] | 0.0 [0.0, 3.1] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |
| `no`, `nothing` or `none` on a subject or an object (`NAR025`) | 6.3 [3.2, 11.9] | 2.5 [0.7, 7.1] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |
| condition as a phrase before a comma (`NAR026`) | 0.0 [0.0, 2.9] | 0.0 [0.0, 3.1] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |
| negated verb: `not`, `n't` or `never` on a verb | 9.4 [5.5, 15.8] | 5.0 [0.0, 10.5] | 10.5 [3.3, 21.1] | 8.0 [0.0, 19.6] |
| sentence without a verb (`NAR029`) | 24.4 [13.3, 35.3] | 28.3 [21.0, 37.0] | 3.5 [0.0, 13.3] | 0.0 [0.0, 7.1] |
| agent verb on a subject that cannot act, e.g. `the parser knows`, `the dict holds` (`NAR017`) | 6.3 [2.6, 11.9] | 5.0 [2.2, 10.5] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |
| passive voice, e.g. `is parsed`, `was built` | 11.8 [5.1, 18.6] | 7.5 [2.9, 13.6] | 10.5 [4.3, 21.1] | 4.0 [0.0, 13.5] |
| clause joined by a colon | 10.2 [5.8, 16.7] | 5.8 [2.0, 11.6] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |

## Code lines and comment density

| | Claude, no skill | /narrative | ratio |
|---|---:|---:|---:|
| code lines, 20 tasks | 8,486 | 8,656 | 1.02 [0.95, 1.09] |
| comment blocks per 100 code lines | 2.91 | 1.24 | 0.42 [0.32, 0.57] |

Shorter with /narrative on 10 of 20 tasks.
