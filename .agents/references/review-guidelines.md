# Review Guidelines

## Every review

- **Scope.** Keep the review read-only. Use the agreed review scope, applicable repository guidance, and the implementation handoff when available. Apply the [coding conventions](coding-conventions.md) to changed code.
- **Evidence.** Assess the reported check results and run focused checks where they can resolve uncertainty. For a correction, verify the fix and recheck affected behavior or coverage.
- **Findings.** List findings by severity with the affected code or test location, evidence, and observable impact. Distinguish confirmed defects from risks and open requirements questions.
- **Outcome.** Report whether the review passes, what you reviewed, which checks you ran, and any evidence or coverage gaps. State when there are no findings.

## Production review

- **Behavior and contracts.** Trace the requirements through the diff and affected callers. Check compatibility requirements, material failure paths, regressions, and interactions with earlier changes when relevant.
- **Ownership.** Check whether the functionality belongs in the changed file or module given its responsibility, callers, and dependency boundaries. Flag a move or split when it would clarify ownership or preserve a boundary.
- **Reuse.** Look for existing code that owns the same rule, transformation, or workflow. Prefer reusing or extending existing code when its contract fits. Recommend extraction when callers share a responsibility and the shared code has a clear home. Name the proposed owner and explain the cost of the current placement or what could drift between copies.
- **Migrations.** Apply the [database migration guidance](database-migrations.md) when the change includes a migration.

## Test review

- **Regression coverage.** Apply the [test design guidance](test-design.md). Trace the intended cases to new or existing tests. Check whether each test's setup, action, and assertions would catch the specified regression. Verify that expected results are derived independently of the production logic being tested. Inspect production code as needed.
- **Placement.** Check whether each changed test belongs in its file and suite given the protected behavior, test layer, and nearby coverage. Suggest a move or split when it would improve discoverability, maintenance, or setup. Name the proposed location and explain the cost of the current placement.
- **Duplication.** Look for tests that exercise the same condition and catch the same regression. Suggest sharing fixtures or helpers that should change together when each test's action and expected outcome stay clear. Name the proposed fixture or helper and explain the cost of the duplication.
- **Changed or removed tests.** Verify that rewrites and removals preserve relevant regression coverage and that removals follow repository rules.
