---
name: ship
description: Implement a requested change, create a single-commit PR, and monitor and repair its checks until they pass or monitoring limits are reached. Use when the user invokes ship or explicitly requests this complete workflow without a planning phase.
user-invocable: true
---

# Ship

Select `ship` from the slash-command picker and treat the accompanying
text as the requested change. For example:

```text
/ship implement ascending and descending sorting in the apps list.
```

Invoking this skill explicitly requests the full workflow, including commits,
pushes, and monitoring repairs. Respect narrower user constraints and permissions;
merging and deployment require a separate request.

1. Implement the requested change and run repository-required checks. Continue
   without a separate planning phase or another approval checkpoint unless the
   user requires one or a blocker needs their input.
2. Follow [ship-pr](../ship-pr/SKILL.md) (`$kamaal-super-mind:ship-pr`) to open
   the PR and monitor it. No separate invocation is needed.
