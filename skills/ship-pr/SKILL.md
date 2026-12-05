---
name: ship-pr
description: Open a single-commit PR for existing changes and monitor and repair its checks. Use when the user invokes ship-pr or explicitly requests both publication and monitoring.
user-invocable: true
---

# Ship Pr

Use `/ship-pr` to publish the changes in scope and see the PR through CI.
Invocation explicitly requests publication and monitoring, including scoped
repair pushes. Merging and deployment require a separate request.

If the user requests only a draft preview, stop at the preview.

1. **Publish.** Follow [pull-request](../pull-request/SKILL.md) to commit as
   needed, push, and open the PR. Verify its URL and published head SHA.
2. **Monitor and repair.** Follow [monitor-pr](../monitor-pr/SKILL.md) on that
   PR and SHA until checks pass or a monitoring stop condition applies.
   Publication and monitoring are part of the same request, including when
   invoked through `ship` or `ship-plan`.
