# AI setup

This repository contains Codex skills, agent configuration, and development guidance. Its two main workflows help you make a scoped change or deliver a change in reviewed milestones.

## Choose a workflow

| Skill | When to use it | How to start in Codex |
| --- | --- | --- |
| [Orchestrate iteration](.agents/skills/orchestrate-iteration/SKILL.md) | The requested behavior fits in a short brief. | Ask for the change. Iteration is the default for implementation requests. |
| [Orchestrate delivery](.agents/skills/orchestrate-delivery/SKILL.md) | The change benefits from agreed requirements, defined test coverage, and independent milestone reviews. | Explicitly ask for `orchestrate-delivery` or the spec-driven delivery workflow. |

### Orchestrate iteration

> Use orchestrate-iteration to add validation to the settings form and cover invalid inputs.

If new test cases are needed, Codex assigns production and test implementation in sequence using the same short brief and reviews each handoff. Otherwise, Codex works solo and adapts existing tests as needed. If new cases become necessary during solo work, Codex passes the work in progress into the delegated workflow.

```mermaid
flowchart LR
    B{New test cases needed?} -->|Yes| A[Write shared brief]
    A --> C[Production implementation and review]
    C --> D[Test implementation and review]
    D -->|Production fixes| C
    B -->|No| E[Implement solo and adapt existing tests as needed]
    E -->|New cases needed| A
    D --> F[Verify and update docs if needed]
    E --> F
```

### Orchestrate delivery

> Use orchestrate-delivery to add team invitations with role selection and expiry.

Codex resolves open decisions within the agreed scope and asks for your input when a material decision falls outside it. The approved production spec guides the test spec, and both guide the milestone plan. Each production milestone passes independent review before the next one starts. Test delivery begins once all production milestones pass, with a separate review for each test milestone.

```mermaid
flowchart LR
    A[Approve production spec] --> B[Prepare test spec]
    B --> P[Plan milestones]
    P --> C[Production delivery and review]
    C -->|Review findings| C
    C --> D[Test delivery and review]
    D -->|Review findings| D
    D --> E[Final validation and documentation]
```

See the [repository agent instructions](AGENTS.md) for the workspace's operating rules.
