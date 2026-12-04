---
name: ship-pr
description: Open a single-commit PR for existing changes and monitor and repair its checks. Use when the user invokes ship-pr or explicitly requests both publication and monitoring.
user-invocable: true
---

# Ship Pr

Use `/ship-pr` to publish the changes in scope and see the PR through CI.
Invocation explicitly requests publication and monitoring, including scoped
repair pushes. Merging and deployment require a separate request.

1. Follow [pull-request](../pull-request/SKILL.md)
   (`$kamaal-super-mind:pull-request`) to commit as needed, push, and open the PR.
2. Follow [monitor-pr](../monitor-pr/SKILL.md)
   (`$kamaal-super-mind:monitor-pr`) on that PR until checks pass or its stopping
   conditions apply. If the user requests only a draft preview, stop at the
   preview.
