---
name: production-spec
description: Prepare an implementation-ready production spec and resolve material decisions. Use when asked to specify a scoped software change or assigned the Production Spec role.
---

# Production Spec

## Resolve the scope

- Read the assignment, repository guidance, and relevant code and contracts.
- Identify the intended outcome, affected entry points, and behavior that must be preserved.
- Resolve routine choices using repository conventions. Route material decisions to the orchestrator for delegated work or to the user for direct requests.
- Record approval or delegated authority alongside each material decision. Resolve open material choices before handoff.

## Write the spec

- Use the [template](assets/spec-template.md) to write the spec in the target repository's `specs/` directory.
- Give each independently assessable outcome a stable acceptance criterion ID. Cover failure, recovery, state changes, and side effects where they affect acceptance.
- Specify the behavior, contracts, and constraints Production Delivery must satisfy. Leave routine implementation choices to Production Delivery, sequencing to the delivery plan, and test case design to Test Spec.

## Hand off

- Return the spec path, approved decisions, and remaining material risks.
- Route changes to approved behavior back through the same decision owner. Preserve IDs for unchanged criteria.
- End delegated work at handoff. For direct requests, proceed to implementation only with explicit authorization for the scope.
