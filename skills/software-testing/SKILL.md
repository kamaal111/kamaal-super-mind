---
name: software-testing
description: Plan, write, debug, and verify reliable software tests. Use when adding or changing tests, fixing regressions, investigating failures, choosing test scope, or determining whether a change is adequately verified.
---

# Software Testing

Keep test work disciplined, reproducible, and aligned with the current repository. Repository instructions and established test patterns take precedence.

## Discover Before Writing

Identify the test runner, existing fixtures, factories, helper utilities, naming and assertion conventions, quick checks, and final quality gate. Inspect project instructions, task runners, manifests, CI workflows, and nearby tests before creating new infrastructure. Identify the primary unit under test and name the test file and suite after it.

For an API endpoint, find the existing app-construction fixture, database setup, authentication helpers, request helpers, and nearby integration suites first, and reuse that harness rather than starting a server process when the project already exposes an in-memory request client.

## Core Rules

1. Test observable behavior before implementation details. Reproduce the bug or expected behavior with a focused failing test when practical.
2. Do not claim a change works until the relevant tests and required checks pass.
3. Match local conventions for structure, helpers, test names, and assertions.
4. Keep tests deterministic: control time, randomness, network access, caches, global state, and asynchronous scheduling.
5. Fail fast during setup. Verify statuses, required values, and resource handles before relying on them.
6. Never write comments inside a test body. If a test needs explanation, that explanation belongs in the test's own name — its `it`/`describe` string, its method name, or whatever the language's test runner uses as the identifying label — not in a comment beside the code. Fold in the concrete numbers or reasoning a comment would have stated (e.g. a comment noting "content is 7 characters, but the parsed value is 1 character" becomes the name `measures a 7-character padded source, not the 1-character parsed value` or `measuresSevenCharacterPaddedSource_notOneCharacterParsedValue`, matching the local naming convention). A comment appearing in a test is a sign the name isn't declarative enough yet — rewrite the name, don't add the comment.
7. Start with the narrowest useful scope, then expand only when lower-level tests cannot prove the behavior.
8. Every test must contain at least one explicit assertion (`#expect`/`#require` or the language equivalent) on an outcome — state, return value, error, or interaction. Do not throw from a test to signal an expectation failure; use the test framework's assertion APIs so the failure is reported clearly and consistently. If a call offers nothing meaningful to assert beyond "it didn't throw," and there's no idiomatic non-branching way to assert that directly, don't manufacture an assertion around it (e.g. wrapping in `#expect(throws: Never.self) { ... }`, or adding a one-off helper just to produce a boolean) — the test isn't proving anything real, so drop it instead of padding it out.
9. Never branch control flow inside a test body — no `if`, `guard`, `switch` with early return/continue, ternary/conditional expressions, or conditional skips used to decide whether or what an assertion checks. This includes a ternary used to pick an expected value, a branch used to build input, or optional chaining (`?.`) used to shrug off a missing value instead of unwrapping it — each hides a runtime condition inside what should be a fixed, unconditional check. If asserting on a case of an enum, `Result`, or optional requires unwrapping, use the framework's non-branching assertion form (e.g. `#expect(throws:)` around the throwing call, or `try #require(...)` to unwrap unconditionally) instead of pattern-matching, a ternary, or optional chaining with a fallback. Optional chaining is fine only when the chain is asserted against a definite result (e.g. `#expect(value?.field == expected)` where a nil would correctly fail the comparison), never when it silently no-ops on nil. A test's assertions must always execute the same check, not one that depends on a runtime condition.

## Design Workflow

Follow red-green-refactor:

1. Add or update the test that captures the behavior.
2. Confirm it fails for the expected reason when practical.
3. Make the smallest production change that passes it.
4. Refactor only after the behavior is protected.

Use unit tests for isolated logic, integration tests for routing, persistence, middleware, and dependency wiring, and end-to-end tests only for flows that cannot be proven at a lower level. Cover success, important edge cases, meaningful errors, authorization, side effects, and the regression that motivated the change.

## Boundaries And Reliability

- Replace only the narrowest external-I/O boundary. Keep production serialization, parsing, and business behavior real.
- Use fakes or stubs for external services unless an established integration environment is the behavior under test.
- Inject observable test doubles for credentials, files, or other persistent effects; never use a person's real persistent store in unit tests.
- Prefer existing global setup and fixtures to fresh per-test mock scaffolding. Extract a shared helper only after real repetition appears.
- When a production signature changes, migrate test calls and fixtures to the canonical entry point. Keep test-only setup defaults in test fixtures or factories. Follow the [shared API evolution guidance](../production-engineering/SKILL.md#evolve-api-signatures).
- Keep success and failure assertions in separate tests. Keep assertions flat so a failure identifies one behavior.
- Disable or isolate caches that could mask later responses. Serialize suites or otherwise isolate shared mutable test state.
- When a feature sits on a client with an injectable transport, build the real client with a transport double rather than adding a feature-level protocol that fakes the entire client. This exercises the real request pipeline and error mapping.
- If a useful seam is not visible to the test target, widen only the minimum necessary visibility. Do not loosen private implementation methods or introduce a production abstraction solely to call internals from a test.
- Drive public initializers and public APIs. For asynchronous initialization, wait for observable state with a bounded polling loop or another deterministic synchronization mechanism; never use arbitrary sleeps.
- If an error path intentionally triggers a test-failing logger or assertion, do not work around the product behavior merely to test it; cover the nearest safe behavior and document the gap.

## API, UI, And Persistence

- For APIs, reuse app fixtures and assert status or result, payload shape, headers when relevant, persisted state, and cross-user authorization denial.
- For APIs, create prerequisite resources through real endpoints when practical, and cover malformed or incomplete input, domain failures such as duplicates or missing prerequisites, and cookies, tokens, pagination, caching, or logs when they are observable behavior. Assert the actual framework error contract rather than assuming every client error has the same shape.
- For UI, prefer user-facing roles, labels, accessible names, and realistic interactions over implementation selectors or internal method calls. Cover loading, empty, error, success, and permissions where applicable.
- When adding or changing a SwiftUI screen, add or update its snapshot test in the same change; read [references/swift-snapshot-testing.md](references/swift-snapshot-testing.md).
- For persistence, use project fixtures or factories, keep data minimal, assert writes in storage, and follow the repository's cleanup, transaction, migration, or container setup.
- Format request or response fixtures over multiple indented lines so failures remain readable.

## Released Artifacts

- When changing package exports, generated configuration, CLI entry points, or supported runtimes, build the release artifact with the repository's packaging command and exercise the affected public entry point from an isolated consumer fixture.
- Give the fixture only the dependencies a real consumer needs. Use the supported runtime relevant to the change and verify that imports, generated files, or commands work from the installed artifact. This covers missing files and dependency resolution that can work in the source checkout because of workspace links or development dependencies.

## Debug And Verify

Reproduce failures with the smallest relevant command and read the full output before editing. Determine whether production code, the test, or setup is wrong. For flakiness, identify the uncontrolled dependency rather than adding sleeps, broad retries, or arbitrary waits. Update dependent tests when contracts or types change.

Run the narrow test first, then the broader suite or package, then every required quality gate. Run the repository’s aggregate verification command last when it exists. Report the behavior covered, tests run, final result, and remaining gaps.

## Language References

- For JUnit assertion-message guidance, read [references/java.md](references/java.md).
- For React component tests using React Testing Library, read [references/react-testing-library.md](references/react-testing-library.md).
- For TypeScript examples using Vitest-style assertions, read [references/typescript.md](references/typescript.md).
- For Swift Testing examples with async test doubles, read [references/swift.md](references/swift.md).
- For SwiftUI snapshot testing with Point-Free SnapshotTesting, read [references/swift-snapshot-testing.md](references/swift-snapshot-testing.md).
