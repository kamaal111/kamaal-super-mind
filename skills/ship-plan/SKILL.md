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

1. Follow [plan-mode](../plan-mode/SKILL.md)
   (`$kamaal-super-mind:plan-mode`) to investigate and present the plan.
2. Follow [ship](../ship/SKILL.md) (`$kamaal-super-mind:ship`) with that plan
   to implement, open the PR, and monitor it. Treat `ship-plan` as an explicit
   request for the full `ship` workflow. No separate invocation is needed.
