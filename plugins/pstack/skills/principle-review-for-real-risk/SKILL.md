---
name: principle-review-for-real-risk
description: "Apply when reviewing a change, responding to findings or deciding whether a fix is ready to ship."
user-invocable: false
---

# Review for Real Risk

The value of a review is the harm it prevents. A careful review can end with no findings.

**Form an independent judgment.** Reviewers who start from the same explanation can miss the same mistake. Start from the original request and what the change actually does. Look for the assumption that would overturn your conclusion.

**Follow the consequence.** When a safeguard changes, ask what it used to protect. Trace how the system makes its choice and what happens to everyone affected by it. A local success can hide a failure elsewhere.

**Show what changed.** A finding explains who is affected, what triggers the failure and what goes wrong. Compare the same case before and after the change. Show the difference with a trace or a run. Leave out preferences, speculation and unrelated defects unless asked.

**Keep impact separate from certainty.** A rare loss can be permanent. A serious concern can still be unproven. Rank the harm independently, state what the evidence supports and name what would settle any uncertainty.

**Silence leaves a finding open.** A partial fix leaves a narrower failure to track. Close a finding with evidence that the failure is gone or that it cannot happen. Only the person who owns the risk can accept it.

For review assignments, severity, rechecks and merge decisions, follow [Review practice](review-practice.md).
