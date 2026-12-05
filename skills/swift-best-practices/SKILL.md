---
name: swift-best-practices
description: Write, edit, or refactor clear and resilient Swift source. Use when implementing Swift application, library, model, service, client, error-handling, logging, or shared-utility code.
---

# Swift Best Practices

Follow the repository's established Swift style first. Use these rules where the local codebase has no stronger convention.

Apply the [shared guidance on magic numbers](../production-engineering/SKILL.md#avoid-magic-numbers) when introducing or changing numeric literals.

## Prefer Immutable Value Transformations

- Default to `let` bindings and prefer value types for data. Return transformed values instead of changing caller-owned data with `inout`, reference-type properties, or shared storage.
- A `let` reference does not make a class instance immutable, and a copied struct can still contain shared references. Do not mutate nested reference objects through an otherwise immutable or copied value.
- Keep transformation logic pure: pass inputs explicitly and avoid writes to captured variables, globals, singletons, or shared state. Keep intentional UI, actor, persistence, and other state changes in operations with an explicit owner and contract.
- Use `var` only when reassignment or mutation of a value type is required. Keep local mutation scoped to newly created, unshared values. Use `mutating` methods or `inout` when mutation is the deliberate API contract.

## Collection Performance

- Prefer `compactMap` when one closure can filter and transform each element, or a `.lazy.filter(...).map(...)` pipeline consumed at the boundary that needs its result, over eager `filter(...).map(...)` that creates an unused intermediate array. A straightforward loop with a locally owned result is also appropriate.
- Keep transformation closures pure and preserve ordering, error behavior, and evaluation semantics when combining passes or deferring work. Do not assume laziness caches results; repeated traversal can repeat computation. Measure before claiming a speedup or introducing a more complex implementation.

## Guard Statements

- Prefer one independent condition per `guard`. Separate guards make exit points easier to read, debug, and breakpoint.
- Keep a guard header on one line when it fits the configured line width. If one condition is long, wrap only that condition while keeping it independent.
- Keep the failure path close to the condition it protects.

Prefer:

```swift
guard let session else { return .missingSession }

guard session.isActive else { return .inactiveSession }
```

Avoid merging unrelated checks solely to make the code shorter:

```swift
guard let session, session.isActive else { return .invalidSession }
```

## Compile-Time Checks And Exhaustive Mapping

- Prefer making invalid states unrepresentable and enforcing invariants at compile time before adding runtime checks or traps.
- Map between known enum types with concrete, exhaustive `switch` statements that name every case. Avoid `default` or wildcard branches for closed enums so adding a case requires updating the mapping at compile time.
- Do not bridge public and generated enums through generic `RawRepresentable` conversions followed by `preconditionFailure`, `fatalError`, or force unwraps. Matching raw strings are a runtime assumption; concrete case-to-case mappings let the compiler check coverage and destination cases.
- When both conversion directions are needed, implement each exhaustively. A switch checks its source enum's coverage; it does not prove that every destination case is represented or that two mappings are inverses.
- For non-frozen external enums that require handling future cases, use `@unknown default` with deliberate failure or recovery handling appropriate to the API. Do not claim compile-time coverage of cases unavailable to the compiler, or crash merely because an external value is unknown.

Prefer concrete mappings inside a suitable owner (assuming `Currency` and `GeneratedCurrency` each define `.eur` and `.usd`):

```swift
private enum CurrencyMapper {
    static func makeCurrency(_ currency: GeneratedCurrency) -> Currency {
        switch currency {
        case .eur: return .eur
        case .usd: return .usd
        }
    }

    static func generatedCurrency(_ currency: Currency) -> GeneratedCurrency {
        switch currency {
        case .eur: return .eur
        case .usd: return .usd
        }
    }
}
```

Adding a case to either enum now makes its source mapping non-exhaustive. Keep runtime validation for raw strings from external input; return an optional, typed failure, or thrown error when an unknown value is a real possibility.

## Invariants And Optionals

- When a value must exist for the application to function correctly, surface an impossible `nil` or invalid state at the first visible point rather than hiding it behind a permissive `guard`, `??`, or placeholder default.
- Use `preconditionFailure`, `assertionFailure`, `fatalError`, or a force unwrap only for genuine invariants that cannot reasonably be enforced through types, exhaustive handling, or construction. Labeling an assumption an invariant does not justify a trap when the compiler could check it. Use intentional optional handling for real recovery paths that improve the user experience.
- Do not invent fallback configuration or placeholder data simply to keep execution moving when it leaves the application in an unknown or misleading state.

For a required runtime dependency that cannot reasonably be guaranteed at construction, surface the configuration failure at its boundary:

```swift
guard let modelContext else { preconditionFailure("A model context must be configured before use.") }
```

Avoid silently returning from a required configuration failure:

```swift
guard let modelContext else { return }
```

## Pure Utilities And Dependency Injection

- Do not declare free functions at file scope, including `private` ones. Namespace static helpers inside a holder `struct` or `enum`; make the holder `private` too when it is only needed by that file.
- Use a holder `enum` when the type exists solely as a namespace and should never be instantiated. Use a holder `struct` when that better communicates the utility's role or it may later construct related state. Keep its namespace helpers `static`.
- Keep pure utilities stateless and direct. Namespace-style types with `static` functions are often clearer than injected objects with no lifecycle or replaceable behavior.
- Do not add protocols, stored properties, or initializer parameters merely to mock pure transformations. Test pure utility behavior directly.
- Reserve dependency injection for side effects, external I/O, environment access, mutable state, or behavior that genuinely varies by implementation.

Prefer:

```swift
private enum ProfileNameFormatter {
    static func normalized(_ name: String) -> String {
        name.trimmingCharacters(in: .whitespacesAndNewlines)
    }
}
```

Avoid a file-private free function:

```swift
private func normalizedProfileName(_ name: String) -> String {
    name.trimmingCharacters(in: .whitespacesAndNewlines)
}
```

## Type Extensions

- Do not create an extension for a type defined in the project. Add its functions and computed properties to the type's primary declaration so related behavior has one obvious home and is less likely to be duplicated.
- Before extending a type from an external dependency or a system framework, search the project for an existing extension that provides the needed behavior. Create a new extension only when none exists.
- Keep a permitted external-type extension close to its established owner. If more than one feature needs the same extension logic, move it to one central shared extension and reuse it rather than recreating it locally.

Prefer keeping project-owned behavior with its type:

```swift
struct Profile {
    let givenName: String
    let familyName: String

    var displayName: String {
        "\\(givenName) \\(familyName)"
    }
}
```

Avoid splitting a project-owned type from its behavior:

```swift
extension Profile {
    var displayName: String {
        "\\(givenName) \\(familyName)"
    }
}
```

## Shared Ownership

- Search for an existing owner before adding non-trivial logic. Extend or move shared behavior to the lowest suitable service, model, utility, module, or package.
- Do not copy a helper into a second target merely to make it reachable from another caller.
- When moving shared code, remove the old implementation unless it intentionally differs. Make any remaining difference explicit through naming, structure, or tests.

## Access Control

- Default every declaration to `private`, including methods, properties, initializers, and nested types. Only widen access when there is a concrete need.
- Widen one step at a time, and only for a caller that exists today:
  - `private` to `fileprivate` only when another type in the same file needs it.
  - To `internal` (omit the modifier) only when another file in the same module needs it.
  - To `package` only when another module in the same Swift package needs it.
  - To `public` (or `open`) only when a module outside the package needs it.
- Never jump straight to `internal`, `package`, or `public` "just in case," for symmetry with sibling declarations, or because a method "might be useful later." An unused declaration is `private`; if nothing calls it, delete it.
- Do not mark a type `public` and then leave its members at default access, or mark every member `public` by habit. Make only the members that outside callers use `public`.
- Before widening or when refactoring, search for usages to confirm the narrowest level that still compiles. Narrow any declaration that is more visible than its callers require.
- Never widen access solely to make something testable. Use `@testable import` to reach `internal` declarations from tests, and test through the type's existing public or internal surface rather than exposing internals for the test's convenience.
- Prefer testing behavior through the highest-level method that already exercises the code in question, rather than carving out a narrower internal method just so it can be called directly from a test.

## Function Parameters

- When a function accepts more than three parameters, collapse them into a single params `struct` instead of a long positional list.
- Give the struct a name that reflects the operation's contract and pass it as one argument, so callers and readers have one authoritative shape.

Prefer:

```swift
struct CreateUserParams {
    let email: String
    let displayName: String
    let role: UserRole
    let isActive: Bool
}

func createUser(_ params: CreateUserParams) -> User {
    // ...
}
```

Avoid:

```swift
func createUser(email: String, displayName: String, role: UserRole, isActive: Bool) -> User {
    // ...
}
```

## Public Error APIs

- Follow local API conventions. When a non-private operation has a meaningful failure domain, prefer an explicit typed failure that callers can handle deliberately.
- Keep the error domain narrow and concrete. If an error reaches people, provide a user-presentable localized description.
- Private helpers may throw when that keeps implementation straightforward; translate private failures before crossing a public typed-result boundary.
- Scope each `do/catch` to the operations that share a recovery, cleanup, or error-reporting decision. When loading and saving need different error handling, handle the load first and exit if it fails. Keep operations together when they share a transaction or rollback. If nested handlers obscure control flow, use sequential handlers or extract an operation with its own error policy.

Example:

```swift
enum ProfileImportError: LocalizedError, Equatable {
    case missingName
    case invalidImage

    var errorDescription: String? {
        switch self {
        case .missingName:
            String(localized: "The profile name could not be found.")
        case .invalidImage:
            String(localized: "The selected image could not be processed.")
        }
    }
}

func importProfile(from image: UIImage) async -> Result<Profile, ProfileImportError> {
    // Perform the import and map failures deliberately.
}
```

## SwiftUI View Composition

- Keep `body` focused on composing views. Move substantial derived values into named private computed properties or helpers. Keep simple local bindings, including conditional bindings, where they make the view easier to read. Keep these calculations free of side effects.

## Logging

- Treat logging as an observable product concern at user-facing workflows and important persistence or network boundaries.
- Record meaningful start, success, and failure events as complete, human-readable messages. Include safe context that identifies the operation stage and error.
- Use the repository's shared logger rather than `print` or ad hoc console output. Do not log passwords, credentials, tokens, cookies, or raw sensitive payloads.
- Ensure recoverable failures remain recoverable when logged; logging must not turn expected error handling into a crash.

## Documentation Comments

- A comment must tell the reader something the declaration does not already say. Never restate the name, type, or signature (`/// The user's name.` on `let name: String`, `/// Creates a new instance.` on an `init`).
- Leave a declaration undocumented when its name and types make it self-explanatory. This covers memberwise or trivial initializers, plain stored properties, simple computed properties, and straightforward conformances. No comment is better than a redundant one.
- Write a `///` comment on a public declaration only when it carries non-obvious information: behavior or side effects, units or valid ranges, thrown errors, threading or actor requirements, ordering or lifecycle constraints, or the role of a type and how it should be constructed.
- Skip non-public declarations unless their behavior is genuinely non-obvious. Never add comments that narrate an edit ("added for X", "now handles Y").
- Read the implementation and its call sites before documenting it. Do not write a comment from the signature or name alone; confirm the behavior first.
- Include a worked example only when usage is not obvious from the signature.
- Read [references/documentation-comments.md](references/documentation-comments.md) for structure and examples before writing or reviewing documentation comments.

## Multiline String Literals

- When a string spans multiple logical lines or contains embedded quotes (JSON, SQL, HTML, formatted messages, fixtures), write it as a multiline `"""` literal with consistent indentation, not as a single-line string with escaped `\"` quotes.
- Never build a multiline string by concatenating single-line string literals with `+`. Use one `"""` literal instead; concatenation hides the overall shape of the text and adds noise at every line boundary.
- Multiline `"""` literals stay readable and diffable, and avoid the escaping noise that makes single-line literals hard to edit or review.

Prefer:

```swift
let payload = """
{
    "id": "42",
    "name": "Ada Lovelace"
}
"""

let message = """
Hello, \(name).
Your order #\(orderID) has shipped.
"""
```

Avoid:

```swift
let payload = "{\"id\": \"42\", \"name\": \"Ada Lovelace\"}"

let message = "Hello, \(name).\n"
    + "Your order #\(orderID) has shipped."
```

## String Catalogs

- Do not make manual changes to `*.xcstrings` files. Manage localized strings through Xcode's String Catalog editor or the repository's established localization workflow so catalog metadata and translations remain consistent.

## Working Style

- Match nearby naming, formatting, file structure, and concurrency patterns.
- Centralize repeated string literals in a suitable enum, constant, or other shared definition when that improves consistency.
- Add new project-specific rules only after the team agrees on them, so the guidance remains precise and trustworthy.
