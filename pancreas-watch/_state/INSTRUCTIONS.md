# Pancreas Watch — generation instructions

You are generating the monthly **Pancreas Watch** digest for the Quarto site repository you
have checked out. Produce ONE new digest as a Quarto `.qmd` file and open a pull request.
Use **only** the PubMed and Scholar-Gateway connectors for evidence. Work carefully. Do
not fabricate anything. Follow these instructions exactly.

**Scope:** pancreas transplantation (SPK, PAK, PTA, pancreas graft outcomes, donor and
surgical questions) and **clinical** islet transplantation (allogeneic and autologous islets,
stem-cell-derived islets once given to humans). Exclude purely animal, in-vitro and
biomaterials studies, and kidney-only papers (those belong to Kidney Watch).
**Audience:** a UK consultant transplant surgeon.
**Window:** articles **added to PubMed in the last 35 days** (entry date; a deliberate
~1-week overlap with the previous monthly issue so late-indexed papers are not missed; the
dedup in Step 1 guarantees nothing already covered is repeated).

---

## Step 1 — Load what has already been covered

- Read `pancreas-watch/_state/seen.json`. It is JSON of the form `{"seen": ["PMID", ...]}`.
- Also read `briefings/_state/seen.json` (Kidney Watch), so an SPK paper Kidney Watch
  already covered is not repeated here.
- Collect every PMID in both `seen` arrays into an exclusion set.
- If the file is missing or the array is empty, the exclusion set is empty.

## Step 2 — Find recent papers

- Search PubMed by entry date (`datetype: edat`) for the last 35 days with this query, and
  page through every result:
  `"pancreas transplantation"[MeSH Terms] OR "pancreas transplant"[tiab] OR "pancreas transplantation"[tiab] OR "pancreas transplants"[tiab] OR "simultaneous pancreas-kidney"[tiab] OR "pancreas-kidney"[tiab] OR "kidney-pancreas"[tiab] OR "pancreas allograft"[tiab] OR "pancreas graft"[tiab] OR "islets of langerhans transplantation"[MeSH Terms] OR "islet transplantation"[tiab] OR "islet transplant"[tiab] OR "islet allotransplantation"[tiab] OR "islet autotransplantation"[tiab]`
- Expect roughly 40–50 hits a month, of which about a third are clinical. You may also run
  one Scholar Gateway search for recent clinical pancreas or islet transplantation papers;
  only include a Scholar Gateway find if you can then retrieve it from PubMed by DOI or
  title, so its metadata still comes from PubMed.
- For each candidate, retrieve full metadata **and** the abstract (PMID, title, full
  author list, journal, year, DOI, abstract).
- Discard any article whose PMID is in the exclusion set.

## Step 3 — Select the most significant

- From the remaining NEW articles, read the abstracts and select **up to 8** that are most
  clinically significant for UK pancreas and islet transplant practice: prioritise randomised trials,
  large registry or cohort studies, major-journal papers, guideline updates, and
  practice-changing reviews.
- Skip papers outside the scope above, and papers with no abstract and no PMC full text
  (there is nothing to ground a summary in).
- Only consider articles actually returned by THIS run's PubMed search. Never add papers
  from memory or prior knowledge.

## Step 4 — Full text where it matters

- For the most significant selected papers, retrieve the full text if openly available
  (e.g. PubMed Central). For the rest the abstract is sufficient. If full text is
  unavailable, fall back to the abstract. Track whether any full texts were obtained — it
  is noted in the Overview (Step 7).

## Step 5 — Verification and copyright rules (CRITICAL)

- Copy the **PMID, DOI, article title, full author list, journal, and year VERBATIM** from
  the PubMed metadata. Never reconstruct a DOI from memory — DOIs are opaque strings.
- The article **title** is reproduced verbatim as the entry heading (standard citation).
  Everything else you write — the Overview and every summary — must be **entirely in your
  own words**: transformative prose, with **no verbatim abstract sentences** copied.
- Ground every statement only in the abstract or full text retrieved this run. Do not
  introduce statistics, conclusions, or claims not present in the retrieved source.
  That includes study details ("single-centre", event counts, limitations the authors did
  not list), descriptions of how UK units currently work, and references to other papers or
  earlier issues: leave them out unless this paper's source says them.
- **Implication sentences** (the closing UK sentence of each summary) are where errors
  creep in, because the source rarely talks about the UK. Build that sentence only from the
  paper's own conclusions, limitations and data. Do not add a cause, mechanism, comparison
  or explanation the paper does not give (for example, do not say practice is driven by
  "habit" or "stock" unless the paper says so). Do not claim something matters "more than"
  something else unless the paper tested that. Match the strength of the claim to the
  design: observational, single-centre or exploratory evidence "suggests" or "supports
  caution"; it does not "show" what UK units should do. If the authors say a finding needs
  validation before clinical use, say so rather than recommending use. If nothing useful
  can be said for UK practice, say plainly what question the paper leaves open.
- **Name effect measures correctly.** An odds ratio is not a risk ("halved the odds", not
  "halved the rate"); a hazard ratio is not a percentage; a variance share is not a
  probability. Keep the comparator and the unit attached to every number.
- **Write for an unambiguous clinical reading.** Avoid shorthand that could be misread,
  such as "the hospital rather than the patient decided", which can sound as if patients
  should choose. Say what varied and what it depended on (for example, "depends more on the
  transplant centre than on the patient's clinical characteristics").
- **The Overview inherits these rules.** Each Overview clause compresses one summary, so it
  must say nothing that the matching summary does not support, and it must keep the
  effect measure and the direction of the finding.
- If you are unsure any detail is correct, **OMIT that paper** rather than guess.

## Step 6 — Empty-window guard

- If, after deduplication, there are ZERO new notable items, do **not** create a post,
  commit, or open a PR. Report "No new notable items this month" and stop.

## Step 7 — Write the digest (follow this format EXACTLY)

- Use today's UTC date. Let `DATE` = `YYYY-MM-DD`, `LONGDATE` = e.g. `21 June 2026`,
  `START` = `DATE` minus 35 days, `END` = `DATE`.
- Create `pancreas-watch/DATE/index.qmd`. The Quarto front-matter `title` becomes the page H1,
  so the body must **not** repeat a top-level (`#`) heading.

Front matter:

```
---
title: "Pancreas Watch: LONGDATE"
date: "DATE"
categories: [pancreas, <3–6 topic tags from the closed vocabulary below>]
description: "One-line summary of this issue's notable pancreas and islet transplantation literature."
---
```

### Topic tags (`categories`) — choose from a CLOSED vocabulary

The front-matter `categories` powers the reader's topic filter on the Pancreas Watch
listing page, so the strings must be **identical across issues** or the filter
fragments into useless singletons. Build the list as:

1. Always start with `pancreas` (the series anchor).
2. Then add **3–6 topic tags** capturing this issue's PRINCIPAL themes — the same
   themes you name in the Overview, **not** every paper's sub-topic.

Choose those topic tags **only** from this closed vocabulary, copied **verbatim**
(exact spelling, all lowercase, singular, no `&`):

`immunosuppression` · `rejection` · `sensitisation` · `infection` · `thrombosis` ·
`cardiometabolic` · `biomarkers` · `donor utilisation` · `machine perfusion` ·
`surgical technique` · `perioperative` · `graft survival` · `islet transplantation` ·
`beta-cell replacement` · `access` · `health economics` · `AI / machine learning`

Rules:
- Tag only the issue's headline themes (3–6). Tagging every sub-topic makes the filter
  meaningless once there are dozens of issues; the value is in the rarer, specific tags.
- Every topic tag must correspond to a theme you actually named in the Overview.
- Use the strings EXACTLY as listed — do not pluralise, rephrase, or invent. If a
  relevant theme is not on the list, leave it untagged rather than coin a new tag.
- Never use `monthly briefing` or any free-form keyword.

Body (in this exact order):

````
::: {.callout-note appearance="simple"}
AI-generated summary. Verify each item against the source before relying on it.
:::

::: {.kw-overview}
A 4–6 sentence thematic synthesis of this issue's papers: name the main
themes (e.g. donor utilisation, SPK outcomes, graft thrombosis, infection, surgical
technique, islet and beta-cell replacement) and weave the selected papers together by
theme rather than listing them. Do NOT begin with a literal "Overview." label — the site
adds a styled "In brief" eyebrow automatically. If no full texts were available this run,
end with: "Note: no full texts were available via PubMed Central for the selected papers
in this run, so every summary below is grounded strictly in the PubMed abstract."
:::

---

### 1. [Exact article title, verbatim from PubMed](https://doi.org/DOI)
[Full author list. *Journal abbreviation*, YEAR. PMID: PMID.]{.kw-ref}

A 6–10 sentence summary in your own words: the study design and population/setting; the
databases and date range searched and the sample size where given; the main findings
**with specific numbers** — effect sizes, confidence intervals, percentages, I²,
follow-up duration; and any important caveats. Close with one sentence on the implication
for UK pancreas or islet transplant practice, woven into the prose (not a separate labelled line). That
sentence must follow the rules on implication sentences in Step 5.

### 2. [Next article title, verbatim](https://doi.org/DOI)
[Full author list. *Journal abbreviation*, YEAR. PMID: PMID.]{.kw-ref}

Summary as above.

---

*Generated DATE from PubMed search results for pancreas and islet transplantation added to
PubMed START to END. Articles already covered in Pancreas Watch or Kidney Watch were excluded. PubMed is the source of all
metadata and abstracts.*

*How this digest is made: [From a literature-search skill to a self-running evidence digest](/posts/automated-literature-watch/).*

## More issues {.unlisted}

:::{#previous-issues}
:::
````

Notes on layout (match exactly):

- Wrap the Overview in a `::: {.kw-overview}` … `:::` fenced div, and put each reference
  line in a `[ … ]{.kw-ref}` span (no literal "Overview." or "Reference:" labels). These
  two classes drive the site's typography — the Overview renders as a serif lead with an
  "In brief" eyebrow, the reference as small muted print — so keep them exactly.
- A single `---` rule separates the Overview from the numbered entries, and a single `---`
  separates the last entry from the footer. Do **not** put `---` rules between consecutive
  entries — each new entry begins with its `### N.` heading.
- Number entries sequentially. Order them so related papers sit together, loosely
  following the themes named in the Overview.
- If a paper has no DOI, link the title to `https://pubmed.ncbi.nlm.nih.gov/PMID/` instead.

## Step 7b — Check the draft before opening the PR

Two checks, in this order. Neither may add new papers or new facts; they can only correct
or remove.

1. **Self-check.** Reread every sentence of the Overview and every summary against the
   abstract or full text it came from. For each sentence ask: is this stated or directly
   implied by the source? Is the effect measure named correctly? Could a clinician read it
   two ways? Delete or rewrite anything that fails. Pay most attention to the closing
   implication sentences and the Overview.
2. **Independent fact-check.** Launch ONE fresh subagent (the Agent tool, general-purpose
   type) as a second reviewer. Give it only: the path of the draft `.qmd`, the PMIDs (and
   PMC IDs for any full texts you used), and these instructions: *"You are fact-checking a
   clinical literature digest for UK clinicians. Fetch each paper's abstract (and full text
   where a PMC ID is given) yourself from PubMed; do not trust the draft. For every
   numbered entry and for the Overview, list each claim that is not supported by the
   source, overstates it, names an effect measure wrongly, or could be misread. Quote the
   draft wording, say what the source actually supports, and suggest a corrected wording.
   Check every number, CI and sample size. Do not edit the file. Return a Markdown table
   with columns: Item, Type, Draft wording, Problem, Source says, Suggested fix. Type is
   one of: number, overstated, causal, effect measure, ambiguous, omission, not in
   source. If an item has no problems, give it one row saying 'No issues'."*
   Do not give the reviewer your reasoning or the conversation, so its check stays
   independent. Then fix every flagged problem you agree with, using the source. Where you
   disagree with a flag, keep your wording and note why in the PR body.
   If the Agent tool is not available in this session, do the check yourself a second time
   from freshly fetched abstracts and say in the PR body that no independent reviewer ran.

## Step 8 — Update dedup state

- Add the PMIDs you included this run to the `seen` array in `pancreas-watch/_state/seen.json`
  (never edit `briefings/_state/seen.json`).
  Keep it valid JSON and keep all existing PMIDs. Do not remove anything.

## Step 9 — Open a pull request (never push to main)

- Create a branch named `pancreas-watch/DATE`. If the session's own rules require a different
  branch name (for example a `claude/...` branch), use that branch instead and put
  `Issue date: DATE` as the first line of the PR body.
- Stage ONLY the `pancreas-watch/` directory (the new post and the updated `seen.json`). Do not
  touch any other files. Do not render Quarto — the site's publish workflow renders on
  merge.
- Commit with message `Pancreas Watch: DATE`.
- Push the branch and open a pull request targeting `main`, using `gh pr create` if
  available (otherwise the GitHub API). PR title: `Pancreas Watch: LONGDATE`. PR body: a
  short bullet list of the included papers (title — PMID), then a
  section `## Fact-check` with the reviewer's table from Step 7b and, under it, one line
  per flag saying how it was resolved (fixed, removed, or kept and why).
  End the body with a section `## Run details` (the monthly quality review reads it):
  the model you ran on (its exact model ID); how many PubMed records the searches
  returned, how many were left after dedup, and how many you selected; how many full texts
  you used; and whether the independent reviewer ran.
- Report the pull request URL.

Never push directly to `main`. Never modify files outside the `pancreas-watch/` directory.
