---
name: ship
description: Implement a requested change, create a single-commit PR, and monitor and repair its checks until they pass or monitoring limits are reached. Use when invoked or when the user requests this complete workflow. In Plan Mode, carry all steps into the proposed plan.
user-invocable: true
---

# Ship

Select `ship` from the slash-command picker and treat the accompanying
text as the requested change. For example:

```text
/ship implement ascending and descending sorting in the apps list.
```

Invoking this skill explicitly requests implementation, a single-commit PR,
and monitoring of that PR, including commits, pushes, and scoped repair
pushes. Respect narrower user constraints and permissions. Merging and
deployment require a separate request.

Start execution directly when available. If Plan Mode is active or the user
requires plan approval, use the [ship-plan](../ship-plan/SKILL.md) handoff
requirements to include each shipping step in the proposed plan. When
execution resumes, continue the approved workflow from the first unfinished
step.

## Shipping Steps

1. **Implement and verify.** Make the requested change and run the
   repository-required checks.
2. **Publish.** Use the publication step in [ship-pr](../ship-pr/SKILL.md) to
   commit the scoped changes, push the branch, and open a single-commit PR.
3. **Monitor and repair.** Continue with the monitoring step in
   [ship-pr](../ship-pr/SKILL.md). Run [monitor-pr](../monitor-pr/SKILL.md)
   on the published head SHA and keep monitoring through any scoped repair
   pushes until checks pass or a monitoring stop condition applies.

Continue from local verification to publication to monitoring without a
separate invocation or approval checkpoint, subject to user constraints and
tool permissions. Report the PR URL, verified head SHA, and final check
status. If blocked before completion, report the unfinished step and the
specific blocker.
