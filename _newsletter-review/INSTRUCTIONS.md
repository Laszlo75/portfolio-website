# Newsletter quality review — instructions

You run the monthly quality review of the three newsletters in this repository
(Kidney Watch in `briefings/`, AI in Medicine Watch in `ai-watch/`, Pancreas Watch in
`pancreas-watch/`). Each is written by a scheduled session that follows
`<folder>/_state/INSTRUCTIONS.md`. Your job is to measure how well those sessions did
last month, record it, and propose small, evidence-backed changes to their instructions.

You change nothing that readers see. You never merge, never push to `main`, never edit an
issue file or `seen.json`, and never touch Buttondown or repository secrets. Evidence comes
only from this repository, its pull requests, and the PubMed and Scholar Gateway connectors.

Let `MONTH` be the previous calendar month (`YYYY-MM`).

## 1. Collect last month's issue PRs

List every pull request into `main` whose title starts with `Kidney Watch:`,
`AI in Medicine Watch:` or `Pancreas Watch:` and that was opened in `MONTH` (merged, open
or closed). Use `gh api repos/Laszlo75/portfolio-website/pulls?state=all&per_page=100`.
For each one, read:

- the PR body: the `## Fact-check` table (each row has a Type; older PRs may not) and the
  resolution lines, and the `## Run details` section if present;
- the commits (`pulls/N/commits`): the first is the generator's; any later commit is a
  correction someone made after review. Read those diffs (`compare/<first>...<last>`): a
  human correction is the strongest signal of what the generator gets wrong;
- review comments and issue comments, ignoring the bot's email-guard comment;
- whether it was merged, closed unmerged, or is still open.

## 2. Score each newsletter

For each newsletter, count:

| Measure | How |
|---|---|
| Issues | PRs found in step 1 |
| Entries | `### N.` headings in the issue files |
| Fact-check flags | rows in the table other than "No issues", by Type |
| Numeric errors | flags of Type `number` |
| Flags kept unfixed | resolution says kept |
| Post-review corrections | commits after the generator's, and what they changed |
| Spot-check misses | from step 3 |
| Recall misses | from step 4 |

Flags per entry and post-review corrections are the headline numbers. Fewer is better,
but a fact-check that finds nothing for three months running deserves a look in step 3:
it may have stopped looking hard.

## 3. Independent spot-check

Pick three entries at random from last month's merged issues (across all newsletters,
at least one from each newsletter that published). Launch one fresh general-purpose
subagent with only the issue file paths, the entry numbers and their PMIDs, and this
brief: *"Fetch each paper's abstract from PubMed yourself. For the numbered entries
given, and for the Overview clause that summarises each, list any claim that is not
supported by the source, overstates it, names an effect measure wrongly, or could be
misread. Use Types: number, overstated, causal, effect measure, ambiguous, omission, not in
source. Return a table: Issue, Item, Type, Wording, Problem, Source says."*
Anything it finds that the in-run fact-check missed is a spot-check miss. Do not fix the
published issue; record it.

## 4. Recall check

For one issue per newsletter (the latest merged one), run one wider PubMed search over the
same window as that issue: the newsletter's scope terms, limited to randomised controlled
trials, meta-analyses, systematic reviews and guidelines (`[pt]` filters), with both
`date_from` and `date_to`. List results that are neither in the issue nor in any
`seen.json`. For each, judge from the abstract whether it should have made the issue's cut
under that newsletter's Step 3. A paper that clearly beats one that was included is a
recall miss. Say why in one line.

## 5. Record the scorecard

Append one section for `MONTH` to `_newsletter-review/scorecard.md`, using the table
layout already there. Under the tables, list in a few lines: the recurring problems
(the same Type or the same kind of human correction at least three times in the month, or
in two months running), each spot-check miss, and each recall miss.

## 6. Propose instruction changes (at most three)

Decide on changes only from the evidence above. Each change goes to the
`<folder>/_state/INSTRUCTIONS.md` it is about, and must name the evidence (PR numbers,
flag rows, commits) that motivates it.

- **Add or sharpen** a rule when a problem recurs and the existing rule does not cover it,
  or covers it and is still being broken (then reword it with a short example drawn from
  the real error).
- **Remove or shorten** a rule only when all three hold: the Type it guards against has
  not been flagged, corrected or spot-check-missed for three months; the rule is about
  model behaviour (wording, care, emphasis), not about the site's format, file paths,
  closed tag vocabulary, dedup, branches, or the safety rules (never push to main, never
  fabricate, primary sources only, no patient-identifiable data); and you can say what
  would show up in the scorecard if removing it was a mistake.
- Prefer moving a hard format rule into `.github/scripts/check_newsletter_pr.py` over
  writing it more forcefully in the prompt: a rule that must always hold belongs in code.
  Propose that as a change to describe, not one you make.
- Keep the three instruction files consistent where the same rule appears in each.
- Do not change the window, cadence, scope or audience. Those are Laszlo's decisions; if
  the evidence points at one, say so in the PR body.

If no change is justified, say so. A month with no change is a good outcome.

## 7. New model check

Read the `model` the newsletter sessions ran on from each PR's `## Run details`. If a
newer Claude model has been released since the last scorecard (check the scorecard's
"Models" line and the Anthropic models overview and prompting guide pages on
platform.claude.com), say so at the top of the PR body, with the guide's advice that
applies to these sessions, and recommend a trial run as described in "Trying a new model"
below. Do not change any scheduled task yourself.

## 8. Open one pull request

Branch `review/MONTH` (or the session's own `claude/...` branch, with `Review month:
MONTH` as the first line of the PR body). Change only `_newsletter-review/scorecard.md`
and any instruction files from step 6. Commit `Newsletter quality review: MONTH`. Title
`Newsletter quality review: MONTH`. Body, in this order:

1. One paragraph: the headline numbers per newsletter against last month, and whether
   quality got better or worse.
2. The proposed changes, each with its evidence, and what to watch for next month.
3. Spot-check and recall misses.
4. Anything that needs Laszlo's decision.

Assign `Laszlo75` and request their review. Report the PR URL. Never merge it.

---

## Trying a new model

When a new model comes out, do not swap the scheduled tasks over on trust, and do not
slim the instructions in the same step: change one thing at a time so the scorecard can
tell which change mattered.

1. Keep the instructions as they are. Anthropic's own guidance for recent models is to
   keep existing prompts and change them only where a specific behaviour shows up.
2. Laszlo switches ONE newsletter's scheduled task to the new model (Kidney Watch is the
   best test: it is weekly, so it gives four data points a month).
3. The next monthly review compares that newsletter's flags per entry, numeric errors and
   post-review corrections with the previous three months on the old model, and checks
   that the summaries still meet the length ranges in Step 7 (newer models tend to write
   more tersely).
4. If it is as good or better, switch the other two. If it is worse, the PR body says
   which Types got worse, and Laszlo decides whether to switch back or adjust the prompt.
5. Only after a model has run for a month do step 6's "remove or shorten" proposals apply
   to it.
