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

Use Python 3.11+ and Git on PATH. From the repository root, install the current checkout into your active Python environment, list configured commands, and run the same fixtures as CI.

```sh
python -m pip install ./scripts/validation
ai-setup-validate --list
ai-setup-validate --groups backend
```

Run `ai-setup-validate` from anywhere inside the repository. It finds `validation.toml` at the Git root and runs each command in its configured repository-relative `cwd`.

Pass one or more phases or named commands to `--groups`, such as `--groups backend:fixtures`. Commands run in phase order `format`, `lint`, `contract`, `backend`, `frontend`, `e2e`, then in TOML order within each phase. The run stops at the first failure.

### Install validation in another repository

Add this line to a tracked `requirements-validation.txt`, replacing `FULL_COMMIT_SHA` with the full SHA of an upstream commit that includes [the package](scripts/validation/pyproject.toml).

```text
ai-setup-validation @ git+https://github.com/roithme0/ai-setup.git@FULL_COMMIT_SHA#subdirectory=scripts/validation
```

From the consumer repository root, run the same install command locally and in CI. Update the SHA in that file to upgrade the runner. Reinstall after changing the pin so it takes effect even when the package version is unchanged.

```sh
python -m pip install --force-reinstall -r requirements-validation.txt
```

Define your repository's commands in a root `validation.toml`. With Ruff installed in the active Python environment, configure a file-scoped lint command.

```toml
[[phases.lint]]
name = "ruff"
executable = "python"
args = ["-m", "ruff", "check"]
cwd = "."
include = ["**/*.py"]
```

Run it with `ai-setup-validate --groups lint:ruff --files changed`. A `format` or `lint` command with `include` requires `--files changed` for staged and unstaged changes plus non-ignored untracked files, or `--files tracked` for files in the Git index. Patterns match case-sensitive, repository-relative paths with forward slashes. Use `*` and `?` within a segment and `**` as a full segment to match zero or more directories.

The runner appends matching file paths as separate arguments relative to the command's `cwd` and skips the command when none match. Commands without `include` receive their configured arguments only. On Windows, use a native interpreter or a repository-owned wrapper for tools shipped as `.cmd` or `.bat` shims.

### Enable Codex validation hooks

Use [`hooks.example.json`](scripts/validation/hooks.example.json) to register `UserPromptSubmit` and `Stop` in the trusted project's `.codex/hooks.json`. Set explicit `--groups` in both platform variants of the Stop command. Launch Codex with the Python environment that contains `ai-setup-validation-hook` on PATH, then use `/hooks` to review and trust the definitions. [Codex hooks documentation](https://learn.chatgpt.com/docs/hooks)

The prompt hook records the initial Git-visible state. Stop validates when that state changes during the turn, using `--files changed` for file-scoped commands across the worktree. A failed check prompts Codex to fix the issue and retries the same selection once. If the retry fails, the hook warns that validation is incomplete. Session and turn records live in `validation/codex` under the worktree's Git metadata directory.
