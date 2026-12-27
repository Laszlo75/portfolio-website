# Paper selection rubric (pilot, version 2)

Two steps, modelled on McMaster PLUS (a fixed methods filter, then clinicians rating
relevance and newsworthiness 1 to 7): <https://hiru.mcmaster.ca/MORE/physicians/overview.html>.
It does not score the writing, the summary length or the journal's name. Score from the
title and abstract, before reading what any issue said about the paper.

## Step 1: red-flag filter (pass, early evidence, or fail)

First name the study type: randomised trial; meta-analysis or systematic review;
registry or large database study; multicentre cohort; single-centre cohort; pilot,
feasibility or first-in-human study; prediction or diagnostic model; quality-of-life,
qualitative or survey study; guideline; other.

A paper **fails** if any of these applies:

- Case report, small case series without a comparison, editorial, narrative review, or
  animal or laboratory work only.
- A review whose included studies are all retrospective and that pools nothing. A review
  is judged by the studies it includes, not by its own design.
- A prediction or diagnostic model never tested in a second patient group (no external
  validation), or with fewer events than its abstract needs for the predictors used.
- No comparison group or adjusted analysis, for a question that needs one (treatment
  effect, risk factor, practice change). Descriptive registry or incidence studies are
  exempt.
- A sample too small for its type: an RCT under 50, or a registry or database study
  under 1,000. Cohorts are not failed on size alone: a small cohort with a comparison
  group passes, and its size counts in step 2. Rare groups (children, retransplants,
  belatacept, a rare disease) and quality-of-life or qualitative studies are judged
  against what that field can recruit; say why in one line.
- A cross-sectional study asking a question about cause, prognosis or change over time.
- A non-randomised study whose only outcomes are laboratory values or surrogates
  (viraemia, a biomarker, a single creatinine) with no clinical outcome.
- Outside the newsletter's scope.

A paper goes on the **early evidence** route instead of failing when it is a pilot,
feasibility, first-in-human or first-description study of a new treatment, technique or
test. Its only red flags must be size or the lack of a comparison group. Early-evidence
papers are labelled as such and are rated in step 2 like any other paper.

## Step 2: two ratings, 1 to 7

- **Relevance** to UK kidney (or pancreas, for Pancreas Watch) transplant practice:
  7 = changes what a UK unit does now; 4 = informs a live question in UK practice;
  1 = applies only to another health system or a very narrow group.
  Before rating, ask two transfer questions and answer each in a few words: could a UK
  unit actually do this under national rules (retrieval sequence, allocation, consent)?
  Does the effect depend on a feature of the study's setting that differs in the UK
  (local versus national sharing, cold ischaemia times, donor mix, drug availability)?
  If either answer rules it out, relevance is at most 2.
- **Newsworthiness**: rated from a recorded search, not from memory. Run one PubMed search
  on the paper's question (its intervention or exposure plus outcome, with "kidney
  transplantation"), limited to RCTs, meta-analyses, systematic reviews and guidelines
  from the last 10 years. Record the query, the number of hits, and up to two earlier
  papers that already answer the question (PMIDs). Then rate:
  7 = a new question or a result that overturns what was known; 4 = adds meaningfully to
  an unsettled question; 1 = repeats a settled finding.

A paper **qualifies** at 4 or more on both. Rank qualifying papers by the sum of the two.

## Issue-level measures

Build the pool: every paper in the issue's window (`datetype: edat`, both dates) that the
scope covers and PubMed tags as a randomised trial, meta-analysis, systematic review,
guideline or multicentre study. Leave out any PMID already in this newsletter's
`seen.json` or in an open issue PR. Score picks and pool together.

- **Picks that fail** step 1, and **picks that don't qualify** in step 2.
- **Missed papers**: pool papers that qualify and rank above the issue's lowest pick.
  Give each in one line.
- **Early evidence**: how many picks took that route (report only).
- **Thin window**: if fewer than eight papers in picks and pool qualify, a shorter issue
  was the right call.

## Rules

- Newsworthiness is the scorer's job and rests on its recorded search; Laszlo checks
  that search rather than rating novelty from memory. Relevance is where his clinical
  judgement calibrates the scorer.
- Score blind: a fresh subagent sees only titles and abstracts, picks and pool mixed in
  one shuffled list, and does not know which were chosen.
- Judge features that can be checked (design, size, validation, events), never a paper's
  country or a journal's name.
- Report numbers as they come out, including bad ones. Put any context on a separate line
  marked "Context".
- Report only. Until Laszlo's second blind calibration (a fresh sample) agrees with the
  scorer, and until the Opus 5.6 trial on Kidney Watch has ended, do not propose
  instruction changes from these measures, and do not add an early-evidence slot to any
  newsletter.

## Calibration history

- 27 Dec 2026, version 1 (0–9 score, 16 papers): agreement with Laszlo on totals was a
  weighted kappa of 0.89, and 0.69 on solid, middle or weak, once a misread size scale
  was corrected. His include decisions tracked novelty, which version 1 did not score:
  hence version 2.
- Check of version 2 against those 16 papers: all five that Laszlo would include pass
  step 1. The 50-patient two-centre apixaban study would have failed a cohort size rule,
  so cohorts are not failed on size alone.
- 27 Dec 2026, version 2 (10 fresh papers, 10–24 Oct window, 5 picked and 5 not):
  Laszlo's own ratings, run through the 4-and-4 rule, gave exactly the papers he would
  include (3 of 10). Agreement with Claude's ratings was moderate: weighted kappa 0.60
  for relevance and 0.56 for newsworthiness; 3 of 10 include decisions differed. Claude
  was more generous on newsworthiness for small surgical studies (robotic transplant
  without native nephrectomy, kidney-first retrieval). Kidney Watch had picked 5 of the
  10, and Laszlo would keep 2 or 3 of them; none of the left-out papers qualified, so
  this was a thin window. Not yet calibrated: needs another sample, with the scorer's
  newsworthiness line checked against earlier evidence.
