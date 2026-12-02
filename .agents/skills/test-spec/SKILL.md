---
name: test-spec
description: Derive regression test cases from an approved production spec. Use for Test Spec assignments or direct requests to specify tests for an approved change.
---

# Test Spec

## Derive the cases

- Start with the approved production spec, assigned scope, and repository guidance. Use the spec and existing contracts to determine expected behavior. Inspect supported interfaces to assess feasibility.
- Apply the [shared test design rules](../../references/test-design.md). Cover material outcomes, including failure, recovery, and compatibility where specified.
- Keep each derived case in the spec. Cite existing tests as candidate coverage when they appear to exercise the same condition and verify the same outcome. Flag relevant tests that cover only part of the case or assert behavior the spec changes. Test Delivery verifies coverage against the finished implementation and decides which tests to keep or change.
- Route unresolved behavior questions to the orchestrator, or to the user on a direct request. Record any affected criteria as gaps until resolved.

## Write and hand off

- Write the test spec in the target repository's `specs/` directory using the [template](assets/test-spec-template.md).
- Give each case a stable ID for milestone planning. Describe the starting condition, action or input, observable result, and test layer. Leave fixtures and test code to Test Delivery.
- Return the test spec path and any unresolved coverage gaps or decisions. End the assignment at the spec handoff.
