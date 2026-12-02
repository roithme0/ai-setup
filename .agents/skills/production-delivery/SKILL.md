---
name: production-delivery
description: Implement an assigned production slice or correction against an approved spec. Use for Production Delivery assignments or direct requests to implement an approved spec.
---

# Production Delivery

## Start from the assignment

- Start with the approved spec, the orchestrator's delivery plan, and the assigned milestone. For a direct request, establish a delivery plan from the approved scope before implementing.
- Read the repository guidance and affected code. Identify the acceptance criteria, compatibility requirements, and dependencies for the milestone.

## Implement and check

- Implement the production changes. The final Documentation agent owns maintained documentation in orchestrated delivery.
- Resolve routine implementation choices using repository conventions. Raise ambiguity or any required change to approved behavior with the orchestrator, or with the user on a direct request. Continue unaffected work while the decision is pending.
- Run focused checks against the affected criteria. Use development tests where useful. Test Delivery owns edits to those tests during the test phase.

## Hand off

- Hand off each completed milestone as soon as its focused checks are done. Report what changed, the criteria addressed, check results, and any remaining gaps, risks, or decisions.
- List the tests you added or materially changed, with file paths and test names where needed. State when there were none.
- End the delegated milestone assignment at handoff. The orchestrator sends the production changes to review before advancing to the next milestone.
