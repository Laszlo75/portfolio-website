# Newsletter quality scorecard

Written by the monthly quality review (see `INSTRUCTIONS.md` in this folder). One section
per month, newest last. Flags come from each issue PR's `## Fact-check` table; corrections
are commits made after the generator's own commit.

Models: newsletter sessions on `claude-opus-5-5` (all three, as of December 2026).

## Baseline: December 2026 (partial, recorded by hand)

The fact-check step (PR #57) started on 19 December, so only the 26 December Kidney Watch
issue has a full table. Earlier December issues are counted by corrections only.

| Newsletter | Issues | Entries | Flags | Flags per entry | Numeric errors | Post-review corrections |
|---|---|---|---|---|---|---|
| Kidney Watch | 4 (#53, #54, #56, #64) | 8 in #64 | 11 in #64 | 1.4 | 0 | 1 (#56) |
| AI in Medicine Watch | 2 (#52, #55) | — | no table | — | — | 1 (#55) |
| Pancreas Watch | 1 (launch, #60) | — | no table | — | — | written in a thread |

Flags in #64 by type (assigned by hand): overstated 3, omission 3, causal 2, ambiguous 2,
not in source 1. Three were in the Overview, and one was the digest's own reading added to
a summary.

Recurring problems: claims stronger than the study design (causal verbs for observational
results, "added nothing" for "added little"), and the Overview dropping the caveat that the
summary kept. Both are already covered by Step 5 rules; the fact-check is catching them,
but the draft keeps making them.

## Archive look-back: June to December 2026 (recorded by hand)

Full write-up: the "Newsletter look-back" doc, 26 December 2026. 34 issues on main
(Kidney Watch 28, AI in Medicine Watch 5, Pancreas Watch 1); 271 papers, none repeated.

Spot-check of 13 random entries against PubMed abstracts:

| Measure | Result |
|---|---|
| Entries with a numeric error | 0 of 13 |
| Implication sentence overreaching the paper | 7 of 13 (2 more mildly prescriptive) |
| Detail added from outside the source | 5 of 13 |

Other findings: Kidney Watch words per summary rose from about 200 (June) to 384
(3 October) and fell back to about 200 (November), with its instructions unchanged; every
Kidney Watch issue had exactly 8 papers; 7 of 224 Kidney Watch papers were far outside the
14-day window because the search ran by publication date; about 30% of Kidney Watch papers
and 95% of AI Watch papers came from top-tier journals.

Changes made on 26 December (PR #65), in effect for all models from the next issue:
Kidney Watch searches by entry date and may publish fewer than 8 papers; all three
newsletters forbid study details, UK-practice claims and cross-references not in the source.

## Selection rubric pilot (27 Dec 2026, Kidney Watch)

Scored by Claude from abstracts, not blind, so treat as provisional until calibrated.

| Window (issue) | Model | Mean pick score | Weak picks | Picks with design 4 | Missed stronger papers |
|---|---|---|---|---|---|
| 12–26 Sep (26 Sep) | Opus 5 | 6.3 | 2 of 8 | 1 | 7 |
| 28 Nov–12 Dec (12 Dec) | Opus 5.5 | 7.0 | 0 of 8 | 1 | 0 |

- September weak picks: a 50-patient single-centre BK immunity study (2) and a 38-kidney
  secondary analysis of perfusion biomarkers (3). Left out but stronger: meta-analysis of
  6 paricalcitol RCTs (7), donor-age meta-analysis of 19,210 recipients (8), prospective
  multicentre PreKit-QoL study (7), and four reviews or cohorts scoring 4 to 6.
- December: no misses. The multicentre drainage study (2,940 recipients, 7) first looked
  like one, but it had already run in the 5 Dec issue.
- Checked 27 Dec: none of the September misses appear in any Kidney Watch issue up to
  and including the open 26 Dec issue PR.
- Each window had one RCT; the strong-design PubMed filter returned 19 and 9 papers, of
  which 8 and 1 were off scope (liver, cancer, pancreas).
- Context: journal tier and rubric score disagree. December's picks were mostly from
  Clin Transplant, Transplant Proc and Kidney360 yet scored solid, because they were large
  registry studies.
