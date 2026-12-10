---
name: orchestrate-iteration
description: Implement and verify scoped changes with sequential production and test implementation, each reviewed by the orchestrator, or work solo when no new test cases are needed. Use by default for implementation requests unless the user explicitly selects another workflow or implementation skill.
---

# Orchestrate Iteration

## Choose a workflow

Use the [test design guidance](../../references/test-design.md) to decide whether new test cases are needed. Check whether existing tests exercise the affected behavior and would catch the same regression. Work solo when existing coverage is sufficient or can be adapted without adding cases. Delegate when new cases are needed.

## Work solo

Implement the change and adapt existing tests as needed. Apply the [coding conventions](../../references/coding-conventions.md) to all code edits and use the test design guidance when adapting coverage. If the change includes a database migration, apply the [database migration guidance](../../references/database-migrations.md) during implementation. Switch to delegation if you discover a need for new cases.

## Delegate and review in order

Use two sub-agents that inherit your model. Before implementation, write one short brief covering the requested behavior, scope, and relevant edge cases. Use the brief in place of separate specs or milestone plans. Give both agents the brief and the [coding conventions](../../references/coding-conventions.md) to apply to their changes.

1. **Production implementation.** Give the production implementation agent ownership of production code. Have them make the change at the boundary that owns the requested behavior and hand it off to you. If the change includes a database migration, have them apply the [database migration guidance](../../references/database-migrations.md).
2. **Production review.** Review the production diff against the brief using the [shared review guidelines](../../references/review-guidelines.md) and their [production review criteria](../../references/review-guidelines.md#production-review). Send findings back to the production implementation agent and review their fixes. Start test implementation only after production review passes.
3. **Test implementation.** Give the test implementation agent ownership of test code. Have them apply the [test design guidance](../../references/test-design.md) when adapting and adding cases. Have them derive expected outcomes from the brief, use the code to locate supported interfaces and wire up tests, then hand the changes off to you.
4. **Test review.** Review the test diff against the brief using the [shared review guidelines](../../references/review-guidelines.md) and their [test review criteria](../../references/review-guidelines.md#test-review). Send test findings back to the test implementation agent and review their fixes. If a finding requires a production fix, return it to the production implementation agent, review the fix, then have the test implementation agent recheck affected cases. Proceed to final verification after test review passes.

## Verify and close

Run the relevant checks on the final changes yourself in either workflow. If the change includes a database migration, apply the [database migration guidance](../../references/database-migrations.md) during verification. Use the [docs skill](../docs/SKILL.md) to decide whether maintained documentation needs an update and make any warranted edits. Summarize the change, verification results, and any material coverage gaps or risks.
