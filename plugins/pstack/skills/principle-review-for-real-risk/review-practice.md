# Review practice

Give one reviewer the implementation context. A second reviewer records an assessment from the request and diff before seeing the rationale, earlier findings or other verdicts. A solo reviewer starts with the same independent assessment. Then every reviewer rechecks all open findings end to end.

Keep one durable record per change across rounds and handoffs. Record each finding’s source, trigger, consequence, priority, evidence and status. Track each exception separately. A fix needs a check that failed before and passed after. Disproof needs evidence ruling out the failure. Deferral names the reason and who accepted the risk.

Use P0 for outages, security breaches or credible permanent data loss, P1 for broken core behavior in normal use, P2 for real edge cases and P3 for minor harm or rare degraded operation. Lead with the worst. Only the user can defer a P0 or P1. Either blocks a merge recommendation while unresolved.

On later rounds, limit the search for new failures to the fix itself. Stop searching when a round finds none. Recheck open findings even when the round finds nothing new. Check the record against the version that would ship. After two fix rounds, return unresolved decisions to the user.
