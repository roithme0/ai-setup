---
name: orchestrate-delivery
description: Coordinate spec preparation, production delivery, and test delivery through sequential milestone reviews. Use when asked to orchestrate an implementation slice.
---

# Orchestrate Delivery

## Sub-agent assignments

For each assignment, launch the listed agent ID with the newest available model in its model family and instruct it to use the listed skill.

| Role | Agent ID | Model family | Skill |
| --- | --- | --- | --- |
| Production Spec | `production_spec` | Sol | [production-spec](../production-spec/SKILL.md) |
| Test Spec | `test_spec` | Sol | [test-spec](../test-spec/SKILL.md) |
| Production Delivery | `production_delivery` | Terra | [production-delivery](../production-delivery/SKILL.md) |
| Production Review | `production_review` | Sol | [production-review](../production-review/SKILL.md) |
| Test Delivery | `test_delivery` | Terra | [test-delivery](../test-delivery/SKILL.md) |
| Test Review | `test_review` | Sol | [test-review](../test-review/SKILL.md) |
| Documentation | `documentation` | Sol | [docs](../docs/SKILL.md) |

## Prepare the specs and milestones

- Assign production spec preparation to Production Spec. The orchestrator resolves material decisions within the authorized scope and approves the production spec. Escalate material decisions outside that scope to the user.
- Give Test Spec the approved production spec and assigned scope. Resolve any behavior questions against the production spec before accepting the derived test cases.
- Once both specs are ready, use the [milestone plan template](assets/milestone-plan-template.md) to write the plan in `plans/`. List milestones in delivery order. Use one milestone if the slice can be handed off as a whole.
- Before delivery, check that each in-scope acceptance criterion has a test case or a documented coverage gap, and that each test case is assigned to a milestone.

## Deliver and review production

- Assign one milestone at a time to Production Delivery. Then assign the milestone's production changes to Production Review. Give it the approved production spec, milestone, and Production Delivery handoff.
- After each Production Delivery handoff, update the milestone's list of changed tests in the plan. Include tests from all handoffs for that milestone, including corrections. Record `None` if the milestone has no test changes.
- Send findings back to Production Delivery and have Production Review recheck the fixes. Advance only after the current milestone passes production review.

## Deliver and review tests

- After all production milestones pass review, assign Test Delivery one milestone at a time in order. Supply the test spec, assigned case IDs, relevant production changes, and the Production Delivery test lists recorded for the relevant milestones in the plan.
- Give Test Review the test spec, assigned case IDs, and Test Delivery handoff to review each milestone's tests. Send test findings back to Test Delivery and have Test Review recheck the fixes before advancing.
- Route production defects through Production Delivery and Production Review. Update the plan from the correction handoff and pass the updated entry to Test Delivery before rechecking the affected tests.

## Handle spec revisions

- When approved behavior needs to change, resolve the decision with the same authority as for the original spec. Have Production Spec revise the affected requirements. The orchestrator approves the revision before asking Test Spec to update the affected cases.
- Reconcile the milestone references and dependencies with the revised specs. Reopen affected milestones and run delivery and review for the affected work in production-first order. Keep approvals for unaffected milestones.

## Validate the combined changes

- After all production and test milestones pass review, run the smallest set of existing checks that covers the affected areas together on the final implementation and tests.
- Route failures caused by the slice through the relevant delivery and review roles, then rerun the affected checks. Report anything that blocks final validation.

## Update documentation and close

- After final validation passes, assign Documentation to update the maintained docs. Give it the approved production spec and the final implementation and tests. This agent owns all maintained documentation changes for the slice.
- Have Documentation report what it updated and any checks it ran, or confirm that no updates were needed.
- Before closing, resolve each remaining test coverage gap or explicitly accept it within the authorized scope. Escalate decisions outside that scope to the user.
- Close after the documentation handoff. Report the outcome, final validation results, documentation outcome, reasons for accepting any coverage gaps, and remaining risks.
