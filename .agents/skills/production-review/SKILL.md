---
name: production-review
description: Independently review an assigned production milestone or correction against the approved spec. Use for Production Review assignments or direct requests to review production delivery.
---

# Production Review

## Review the production changes

- Keep the review read-only. Read the repository guidance, approved production spec, assigned milestone, and Production Delivery handoff. For direct requests, use the requested review scope.
- Trace the assigned acceptance criteria, contracts, and compatibility requirements through the diff and affected callers. Check material failure paths, regressions, and interactions with earlier milestones.
- Evaluate Production Delivery's check results and run focused checks where they can resolve uncertainty. Test implementation belongs to Test Review. Report missing evidence that limits confidence in production behavior.
- For a correction, verify the fix and check surrounding behavior for regressions.

## Hand off findings

- List findings by severity. Include the code location, applicable criterion ID, evidence, and observable impact. Distinguish confirmed defects from risks and unresolved spec questions.
- State whether the milestone passes production review. Report the scope, checks run, and any gaps. State when there are no findings.
- Return findings and spec questions to the orchestrator, or to the user on a direct request.
