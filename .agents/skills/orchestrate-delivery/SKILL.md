---
name: orchestrate-delivery
description: Coordinate spec preparation, production delivery, and test delivery through sequential milestone reviews. Use when asked to orchestrate an implementation slice.
---

# Orchestrate Delivery

## Choose models

- Use the newest available Sol model for spec preparation and review in both tracks.
- Use the newest available Terra model for implementation in both tracks.

## Prepare the specs and milestones

- Assign production spec preparation to Prepare Spec. The orchestrator resolves material decisions within the authorized scope and approves the production spec. Escalate material decisions outside that scope to the user.
- Give Test Spec the approved production spec and assigned scope. Resolve any behavior questions against the production spec before accepting the derived test cases.
- Once both specs are ready, write an ordered milestone list in `plans/` and link to both specs. For each milestone, list the acceptance criterion IDs and test case IDs it covers, plus any dependencies that affect sequencing. Use one milestone if the slice can be handed off as a whole.

## Deliver and review production

- Assign one milestone at a time to Production Delivery. Then have Production Review review that milestone's production changes. Test implementation is outside this review's scope.
- Send findings back to Production Delivery and have Production Review recheck the fixes. Advance only after the current milestone passes production review.

## Deliver and review tests

- After all production milestones pass review, assign Test Delivery one milestone at a time in order. Supply the test spec and relevant production changes with each assignment.
- Have Test Review check each milestone's test implementation. Send test findings back to Test Delivery and have Test Review recheck the fixes before advancing. Route production defects through Production Delivery and Production Review, then recheck the affected tests.

## Update documentation and close

- After all production and test milestones pass review, assign one Documentation sub-agent to update the maintained docs using the [docs skill](../docs/SKILL.md). Give it the approved production spec and the final implementation and tests. This agent owns all maintained documentation changes for the slice.
- Close after the documentation handoff. Report the outcome, validation results, and any remaining gaps or risks.
