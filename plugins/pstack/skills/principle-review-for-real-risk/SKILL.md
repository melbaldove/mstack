---
name: principle-review-for-real-risk
description: "Apply when you review a diff, and when you act on review findings from a person, a bot, or a subagent. Report and fix only what the change breaks, with proof, and stop looking for new risks when a round finds none."
user-invocable: false
---

# Review for Real Risk

A review is worth what its findings would cost if they shipped. Each finding that is not a real risk costs the author a fix, a test, and another round of review, and that work hides the findings that matter. A reviewer that reports everything it can think of trains its readers to ignore it.

## Independent review

For two reviewers, give one the implementation context and the known risks. Give the other the original request and the diff for this round, with access to the code and tests. Use the full change against the base initially and only the fix diff on later rounds. Have that reviewer record an independent assessment before reading the implementation rationale, prior findings or other verdicts. In the initial brief, give a path to the review record and say to open it only after recording that assessment. Both reviewers must then recheck them. If only one reviewer is available, use the same two passes.

Trace a changed guard back to how its inputs were chosen and forward through the side effect and acknowledgment. Compare what the base protects with what the change still protects. Try a plausible wrong target, missing or stale state, or partial failure that could invalidate the choice. Check that the regression test fails without the protection and that fixtures match the real query result. Use **principle-earn-each-test** for database verification.

## What earns a finding

A finding names a failure that the change introduces or exposes: a caller, user, or operator gets a wrong result, loses data, gains access they should not have, or can no longer build or run the code. It names the input or state that triggers the failure and the wrong outcome.

Leave out:

- Style, naming, and structure, unless the user asked for a quality review.
- Risks that need a future change to matter, and defensive checks for states the code cannot reach.
- Problems in code that the change does not touch or newly depend on.
- Duplicates. Merge findings that share a root cause.

## Prove it

Trace each finding end to end, or run it: a failing test, a repro script, or command output that shows the wrong behavior. Do not report a finding that depends on code you can read but did not. When you cannot prove a finding and it would be severe, mark it unproven and say what evidence would settle it. Keep it open until then.

Rank the findings by what they would cost in production and lead with the worst. State each one's severity honestly. Use P0 for an outage, permanent data loss or a security breach, P1 for a broken core path in normal use, P2 for an edge case with real impact and P3 for minor harm or a rare failure in degraded operation. No findings is a valid result.

## Carry findings across rounds

The lead keeps one durable review record per PR or branch outside the tracked tree. Use `$(git rev-parse --git-common-dir)/reviews/` or an existing private task record. Read it before each round and after a handoff or context reset. Update it after each review and fix. Give each reviewer every open item and its evidence for the recheck.

- Record the source, trigger, wrong outcome, priority, evidence and status of every finding. Split any exception to a fix into a separate unresolved item. If cleanup handles a timeout, for example, check what happens when the worker exits before cleanup runs.
- Judge impact independently of the original rating. Credible permanent data loss is P0 even when rare. Keep uncertainty about the evidence separate from severity.
- Start each item as **unresolved**. Mark it **fixed** with the commit and a regression check that failed before and passed after. Mark it **disproven** with a trace or run that rules out the trigger or outcome. Mark it **deferred** with the reason and who accepted the risk. Deferral of a P0 or P1 requires the user's explicit decision.
- Before recommending a merge, reconcile the record against the current head. Report outstanding risks worst first. An unresolved P0 or P1 blocks the recommendation, even when the latest reviewer found nothing new.

## Acting on findings

- Fix a finding that clears the bar. For one that does not, reply with the reason, in one line, and leave the code alone.
- A fix gets at most one regression test, per **principle-earn-each-test**.
- Look for new risks only in the fix's diff on later rounds. Recheck open findings end to end, including unchanged callers, retries and recovery where relevant.
- The diff-only rule is for code. A design or a document rests on a premise that no fix's diff contains, so test the premise before the first fix round: run a spike, or give one round to arguing for a simpler design.
- Stop looking for new risks when a round finds none. Silence in a later round leaves earlier items open. After two rounds of fixes, when a blocking finding remains, stop and report it with its evidence, and let the human choose another round, a narrower change, or to drop it.
