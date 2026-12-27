# Paper selection rubric (pilot)

Scores how strong each chosen paper is, from facts that can be checked in its abstract.
It does not score the writing, the summary length or the journal's name. Fix the scores
before reading what the issue said about the paper.

## Per-paper score (0 to 9)

| Item | Points |
|------|--------|
| **Design** | 4: randomised trial, meta-analysis of randomised trials, or a formal guideline. 3: prospective multicentre cohort, national or multinational registry, systematic review or meta-analysis of observational studies, target trial emulation. 2: retrospective multicentre cohort or multi-site database (such as TriNetX). 1: single-centre retrospective study, secondary analysis of a trial arm. 0: case report, small case series, narrative review, editorial, animal or laboratory-only study. |
| **Size** | 2: 1,000 or more patients (randomised trial: 200 or more). 1: 100 to 999 (trial: 50 to 199). 0: fewer than 100 (trial: under 50), or not stated. A review counts the patients it pooled. |
| **Comparison** | 1: a control group, or an analysis adjusted for confounders. 0: a single group described. |
| **Endpoint** | 1: an outcome patients feel or that decides care: death, graft loss, rejection, delayed graft function, infection, admission, quality of life, kidneys transplanted. 0: a laboratory value, imaging or biomarker only. |
| **Relevance** | 1: answers a question UK kidney transplant teams face. 0: off scope, or depends on a system that does not apply in the UK (for example a US payment or allocation rule). |

**Solid**: 5 or more. **Weak**: 3 or less.

## Issue-level measures

Score every chosen paper, and every paper in the same window that the newsletter's
scope covers and that PubMed tags as a randomised trial, meta-analysis, systematic
review, guideline or multicentre study (`[pt]` filters, `datetype: edat`, both dates).
Drop pool papers that are off scope, and any PMID already in this newsletter's
`seen.json` or in an open issue PR (it ran, or will run, in another issue), before
scoring them.

- **Mean pick score** and **weak picks** (number of chosen papers scoring 3 or less).
- **Missed stronger papers**: pool papers left out that score above the issue's weakest
  pick. Give each in one line with its score.
- **Thin window**: if fewer than eight papers in pick and pool combined score 5 or more,
  a shorter issue was the right call. Say so, rather than counting the issue as weak.
- **Design mix**: how many picks scored 4 on design.

## Rules

- Score blind: use a fresh subagent that sees only titles and abstracts, mixed in one
  shuffled list, without knowing which papers were chosen.
- Report the numbers as they come out, including bad ones. Do not explain a low score
  away in the same paragraph; put any context on a separate line marked "Context".
- Until Laszlo has checked the rubric against his own blind scores (see the scorecard),
  report these measures only. Do not propose instruction changes from them.
