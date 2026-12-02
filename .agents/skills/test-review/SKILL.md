---
name: test-review
description: Independently review test implementation against assigned test spec cases. Use for Test Review assignments or direct requests to review specified tests.
---

# Test Review

## Review test coverage and quality

- Keep the review read-only. Read the repository guidance, test spec, assigned case IDs, and Test Delivery handoff. For direct requests, use the requested review scope.
- Trace each case to the new or existing test that covers it. Verify the setup, action, and assertions would catch the specified regression. Apply the [shared test design rules](../../references/test-design.md).
- Check that rewritten or removed tests preserve relevant regression coverage and that removals follow repository rules. Inspect production code as needed to evaluate what a test exercises. Route suspected production defects and spec questions to the orchestrator, or to the user on a direct request.
- Assess Test Delivery's check results and run focused checks where they can resolve uncertainty. For corrections, verify the fix and recheck affected coverage.

## Hand off findings

- Report findings by severity with the applicable case ID, test location, evidence, and regression impact.
- State whether the milestone passes test review. Include checks run, unresolved coverage gaps, and whether there were any findings.
