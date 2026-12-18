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
flowchart TD
    Assess{"Orchestrator<br/>Are new test cases needed?"}
    Assess -->|No| Solo["Orchestrator<br/>Implements the change solo<br/>and adapts existing tests as needed"]
    Assess -->|Yes| Brief["Orchestrator<br/>Writes a shared brief"]
    Brief --> Production["Production Agent<br/>Implements the change"]
    Production --> ProdReview["Orchestrator<br/>Reviews the production handoff"]
    ProdReview -->|Fixes needed| Production
    ProdReview -->|Approved| Tests["Test Agent<br/>Implements new test cases"]
    Tests --> TestReview["Orchestrator<br/>Reviews the test handoff"]
    TestReview -->|Test fixes needed| Tests
    TestReview -->|Production fixes needed| Production
    Solo --> Verify["Orchestrator<br/>Verifies and updates docs as needed"]
    TestReview -->|Approved| Verify
```

### Orchestrate delivery

> Use orchestrate-delivery to add team invitations with role selection and expiry.

Codex resolves open decisions within the agreed scope and asks for your input when a material decision falls outside it. The approved production spec guides the test spec, and both guide the milestone plan. Each production milestone passes independent review before the next one starts. Test delivery begins once all production milestones pass, with a separate review for each test milestone.

```mermaid
flowchart TD
    ProdSpec["Production Spec Agent<br/>Drafts the production spec"] --> Approve["Orchestrator<br/>Resolves decisions with user input as needed<br/>and approves the production spec"]
    Approve --> TestSpec["Test Spec Agent<br/>Derives cases from the approved spec"]
    TestSpec --> Plan["Orchestrator<br/>Accepts the test spec and plans milestones"]
    Plan --> Production["Production Delivery Agent<br/>Implements one milestone"]
    Production -->|Implementation handoff| ProdReview["Production Review Agent<br/>Reviews the milestone"]
    ProdReview -->|"Orchestrator<br/>Routes fixes or assigns the next milestone"| Production
    ProdReview -->|All production milestones approved| Tests["Test Delivery Agent<br/>Implements tests for one milestone"]
    Tests -->|Test handoff| TestReview["Test Review Agent<br/>Reviews the milestone tests"]
    TestReview -->|"Orchestrator<br/>Routes fixes or assigns the next milestone"| Tests
    TestReview -->|All test milestones approved| Validate["Orchestrator<br/>Validates the combined changes"]
    Validate --> Docs["Documentation Agent<br/>Updates docs as needed"]
    Docs --> Close["Orchestrator<br/>Reports the outcome"]
```

See the [repository agent instructions](AGENTS.md) for the workspace's operating rules.

## Run repository validation

The template includes a [Validation workflow](.github/workflows/validation.yml) and a starter [validation.toml](validation.toml). The workflow installs the commit pinned in [requirements-validation.txt](requirements-validation.txt) and checks the configuration on pull requests. It reports when no CI checks are configured.

For local runs, use Python 3.11+ and Git on PATH. From the repository root, install the runner into your active Python environment and list the configured commands.

~~~sh
python -m pip install --force-reinstall -r requirements-validation.txt
ai-setup-validate --list
~~~

Add your project's checks to `validation.toml`. For example, install Ruff locally and before the workflow runs validation, then configure a file-scoped lint command.

~~~toml
[[phases.lint]]
name = "ruff"
executable = "python"
args = ["-m", "ruff", "check"]
cwd = "."
include = ["**/*.py"]
~~~

Run the example locally with `ai-setup-validate --groups lint:ruff --files changed`. CI runs all configured commands outside the `format` phase and uses tracked files for file-scoped commands. Add your project's tool installation steps before validation in the workflow.

To upgrade, change the commit pin in `requirements-validation.txt` and reinstall locally. To opt out of CI validation, remove `.github/workflows/validation.yml`. If you also opt out of local validation, remove `requirements-validation.txt` and `validation.toml`.

See the [Validation Runner documentation](https://github.com/roithme0/validation-runner/blob/a3520f537d22e8c9a6da3b16a1e1f49c6269ecba/README.md) for phase selection, file patterns, and the optional Codex hooks.
