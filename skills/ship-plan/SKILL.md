---
name: ship-plan
description: Plan and implement a requested change, create a single-commit PR, and monitor and repair its checks until they pass or monitoring limits are reached. Use when the user invokes ship-plan or explicitly requests this complete workflow.
user-invocable: true
---

# Ship Plan

Select `ship-plan` from the slash-command picker and treat the accompanying
text as the requested change. For example:

```text
/ship-plan implement ascending and descending sorting in the apps list.
```

Follow [plan-mode](../plan-mode/SKILL.md) to investigate and present the plan.
Use the [Shipping Steps](../ship/SKILL.md#shipping-steps) to make the proposed
plan a self-contained handoff:

1. **Implement and verify.** Describe the repository changes and name the
   local checks to run.
2. **Publish.** Describe how the executor will commit the scoped changes,
   push the branch, and open a single-commit PR. Name the target repository
   and base branch when known. Specify that execution will capture the PR URL
   and published head SHA.
3. **Monitor and repair.** Describe how the executor will monitor checks on
   the published head SHA using [monitor-pr](../monitor-pr/SKILL.md), verify
   each replacement SHA after any scoped repair push, and report the final
   status when checks pass or a monitoring stop condition applies.

Put all three steps in the proposed plan itself. State that approving the
plan authorizes the full `ship-plan` workflow, including publication and
scoped repair pushes, subject to the user's constraints and tool permissions.
While Plan Mode is active, keep those actions in the plan. Once the user
approves and execution is available, follow [ship](../ship/SKILL.md) from
the first unfinished step through publication and monitoring. Continue after
local checks without a separate `ship-pr` or `monitor-pr` invocation.
