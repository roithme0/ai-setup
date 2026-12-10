---
name: production-delivery
description: Implement an assigned production slice or correction against an approved spec. Use only for Production Delivery assignments in the Orchestrate Delivery workflow.
---

# Production Delivery

## Start from the assignment

- Use the approved production spec, plan, and assigned milestone.
- Read repository guidance and affected code. Identify the milestone's criteria, compatibility requirements, and dependencies.

## Implement and check

- Apply the [coding conventions](../../references/coding-conventions.md) when implementing production changes.
- Implement the production changes. Documentation owns updates to maintained docs.
- Resolve routine implementation choices using repository conventions. Raise ambiguity or any required change to approved behavior with the orchestrator. Continue unaffected work while the decision is pending.
- Apply the [database migration guidance](../../references/database-migrations.md) when writing or changing a database migration.
- Run focused checks against the affected criteria. Use development tests where useful. Test Delivery owns edits to those tests during the test phase.

## Hand off

- Hand off the milestone as soon as focused checks are done. Report changes, criteria addressed, check results, and remaining gaps, risks, or decisions.
- List tests added or materially changed by file path and test name where needed. Report `None` when there were no test changes.
- End the assignment at handoff for Production Review.
