---
name: plan-mode
description: Create implementation-ready plans that another agent can execute without the planner's conversational context. Use when planning a code, configuration, documentation, migration, or multi-step repository change, especially before handing implementation to another agent or team.
---

# Plan Mode

Produce a plan that is complete in the information an implementer needs and economical in everything else. Treat the plan as a scoped execution handoff: investigate enough to avoid guessing, then retain only the findings needed to implement and verify the requested outcome without reopening unrelated problems.

## Investigate Before Planning

1. Establish the requested outcome and explicit non-goals before investigating. Use them to decide what is relevant.
2. Read the repository instructions and inspect the current implementation, callers, tests, configuration, and task-runner commands relevant to the request.
3. Identify the behavior owner and the observable contract: inputs, outputs, state changes, error behavior, compatibility requirements, and affected consumers.
4. Resolve material uncertainty through repository evidence. List any remaining assumptions that affect scope, behavior, implementation, or validation explicitly so the user can review and correct them.
5. Do not write an implementation plan until each step can name its target and intended result.

## No Computer Use

Planning is read-only investigation. Do not use computer use, desktop or browser automation, screenshots, or GUI control, and do not launch or drive the app to observe it. Learn the current behavior from the code, tests, configuration, logs, and read-only commands instead. If a question can only be answered by running or looking at the live app, record it as a manual check in `Validation` or `Handoff notes` for the implementer rather than performing it during planning.

## Scope Discipline

Research verifies the boundary of the requested work; it does not expand that boundary.

- Include a finding only when it changes an implementation step, validation case, compatibility constraint, or prerequisite for the requested outcome.
- Do not add opportunistic fixes, refactors, migrations, test cleanup, adjacent defects, or future work merely because investigation revealed them.
- State the required behavior and explicit non-goals in `Scope and decisions` when they prevent plausible but out-of-scope work.
- If an adjacent issue must be mentioned, put it in `Handoff notes` in one sentence, label it out of scope, and do not create an implementation step for it.
- If an uncertainty does not materially affect the requested outcome, use the smallest compatible assumption and omit it from the handoff.

## Write the Plan

Start with a one-sentence outcome. Then use the following sections when applicable:

- **Scope and decisions**: State the required behavior, explicit non-goals, and confirmed decisions.
- **Assumptions**: List unresolved assumptions separately from confirmed facts and decisions. See `Make Assumptions Reviewable`.
- **Before and after**: Required whenever changes are planned. Present the current behavior or state and the proposed behavior or state for each distinct change, using the same concrete input or scenario so the difference is clear. See `Present Before and After`.
- **Examples**: Concrete examples of the behavior the plan will deliver. See `Examples as Requirements`.
- **Implementation steps**: Order steps by dependency. For every step, name the file path and the specific symbol, route, schema, component, or configuration block to change. State the precise change, the resulting behavior, relevant data/control flow, compatibility or failure handling, and any required follow-on edits. Include rationale only when it selects between plausible implementations.
- **Validation**: Derive tests from the `Examples`: each example becomes at least one test case. Name the exact tests to add or change, their cases and assertions, relevant existing tests to run, required commands, and any manual checks. Cover success, failure, authorization/ownership, boundary, migration, or compatibility cases when they apply.
- **Delivery**: When the requested workflow includes publication or monitoring, include those actions as ordered execution steps with their completion conditions. For `ship` and `ship-plan`, use the [ship-plan handoff](../ship-plan/SKILL.md) so the approved plan carries the full workflow into execution.
- **Handoff notes**: List only blockers, prerequisites, out-of-scope adjacent issues, or decisions that the implementer cannot discover from the steps.

## Present Before and After

Whenever the plan proposes changes, include an explicit **Before and after** comparison. Show what happens today and what will happen after implementation for each distinct behavior or state being changed. Use paired examples or a table with clearly labeled `Before` and `After` entries; for a new capability, state that it is currently absent.

Ground the `Before` entry in repository evidence and make the `After` entry concrete enough to verify. If current behavior cannot be confirmed, label that uncertainty and reference its assumption instead of inventing a baseline. Reuse these comparisons in `Examples` where useful, and derive validation cases from the proposed outcomes.

## Make Assumptions Reviewable

Do not bury assumptions in implementation steps or present them as established requirements. Give each material assumption a stable label such as `A1` so the user can correct it directly. For each one, state:

- What is assumed, in concrete terms.
- Why the assumption is needed and what evidence or missing information it rests on.
- Which decisions, examples, implementation steps, or validation cases depend on it, and what would change if it were wrong.

Reference the label where the plan relies on the assumption. When the user corrects one, revise the assumption and every dependent part of the plan. If there are no material assumptions, say so briefly. An assumption does not resolve a blocker: ask for missing information when a wrong guess would prevent a usable plan.

## Examples as Requirements

Show what will be built, not only describe it. Examples are the requirements: the implementer writes tests from them first, and the implementation is done when every example passes. Write each example with concrete values, never placeholders like `<value>`, and include the exact expected result.

Include the kinds that apply to the change:

- **Endpoints**: method and path, query parameters, request payload, and the response status and body. Add requests that will be rejected, each with its status and error body (invalid payload, missing or malformed parameters, unauthenticated, forbidden, not found, conflict).
- **Functions, methods, and components**: signature and example calls with inputs and outputs, including inputs that throw, return an error, or return empty.
- **CLI commands and configuration**: invocation with arguments or settings and the resulting output, exit code, or effect.
- **Data and state changes**: a before and after of the record, schema, or file.
- **Other important cases**: boundaries (empty, maximum, duplicate, unicode, time zones), ordering, idempotency and retries, concurrency, authorization and ownership, backward compatibility, and failure of dependencies. Add any case where a wrong guess would change behavior, even if it is not listed here.

Keep examples few and decisive: one per distinct behavior, not variations of the same one. Mark each example as accepted or rejected so the boundary is explicit. If an example cannot be written concretely, the requirement is not yet understood; investigate further before planning.

## Detail Standard

Make every detail actionable. An implementer who has not seen the planning conversation must be able to determine what to edit, how the behavior should work, and how to verify it.

- Include repository-derived paths and symbols instead of vague phrases such as "update the backend" or "add tests."
- Describe behavior, constraints, and interfaces rather than prescribing incidental syntax.
- Specify ordering when one change depends on another.
- Separate confirmed facts from assumptions and choices.
- Remove chronological discovery narration, alternatives already rejected, generic best practices, and implementation trivia that neither changes a decision nor helps execute or validate a step.
- Do not pad a plan with boilerplate sections that are not relevant to the task.

Before delivering the plan, reread it as a fresh implementer. Tighten any step that needs missing context; remove any sentence that would not guide an implementation or verification decision.
