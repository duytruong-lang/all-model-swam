# PAL Orchestra (`all-model-swam`)

Native Google Antigravity plugin for orchestrating **Gemini (Antigravity Native) + OpenAI GPT (Codex CLI) + Anthropic Claude (Claude Code CLI)** through [BeehiveInnovations/pal-mcp-server](https://github.com/BeehiveInnovations/pal-mcp-server) (`clink`), using your existing **ChatGPT Plus/Pro** and **Claude Pro/Max** subscriptions with **zero API keys required**.

## Why This Exists

- **100% Policy-Clean:** Uses Antigravity's official Plugin + MCP protocol (`pal-mcp-server` `clink`) to invoke the official local `codex` and `claude` CLI binaries. No OAuth token extraction, no third-party proxy servers, and no runtime patching.
- **Picker-First Everywhere (Zero Memorization):** Every command opens native Antigravity interactive pickers (`ask_question`) populated live from your machine's installed model catalog when parameters are omitted. Forget the subcommands? Just type `/pal`.
- **Fast Path for Power Users:** Pass explicit `<model>:<effort>` prefixes (for example `/gpt gpt-6.3-astra:xhigh ...` or `/claude opus:high ...`) to skip the picker and execute immediately.
- **Native Workspace Experience:** Full read/write workspace permissions aligned with native Antigravity models, live progress checklists (`update_steps`) during multi-model runs, and `continuation_id` session reuse.
- **Single Source of Truth:** Tune default models, reasoning efforts, task routing, and orchestration presets in one file (`orchestra.yaml`) or directly from chat via `/orchestra-config`.

---

## Architecture

```mermaid
flowchart TD
    User["User in Antigravity Chat"] --> Entry{"Slash Command"}
    Entry -->|"/pal (Master Menu)"| Master["Interactive Picker (ask_question)"]
    Entry -->|"/gpt, /claude, /orchestra, /orchestra-config"| Check{"Params provided?"}

    Master --> Check
    Check -->|"Missing params"| Picker["Native Picker: Model / Effort / Role / Mode"]
    Check -->|"Explicit params (Fast Path)"| Exec["Execute immediately"]
    Picker --> Exec

    Exec --> Steps["Live Checklist (update_steps) for /orchestra"]
    Steps --> MCP["PAL MCP Server (pal-orchestra_pal -> clink)"]
    MCP --> Codex["Official codex CLI (~/.pal/cli_clients/codex.json)"]
    MCP --> Claude["Official claude CLI (~/.pal/cli_clients/claude.json)"]
    Codex --> GPT["ChatGPT Plus/Pro Subscription"]
    Claude --> CL["Claude Pro/Max Subscription"]
```

---

## Prerequisites

1. **Google Antigravity** (App or `agy` CLI).
2. **`uv` / `uvx`** (runs `pal-mcp-server` cleanly in an isolated environment):
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```
3. **Official OpenAI Codex CLI** (signed in with your ChatGPT Plus/Pro account):
   ```bash
   codex login
   codex login status
   ```
4. **Official Claude Code CLI** (signed in via browser OAuth with your Claude Pro/Max account):
   ```bash
   curl -fsSL https://claude.ai/install.sh | bash
   claude login
   ```

*(You can start with just `codex` installed; `/orchestra` gracefully skips `claude` until you install and sign in to `claude`, then run `/orchestra-config sync`.)*

---

## Quick Start

```bash
git clone https://github.com/duytruong-lang/all-model-swam.git
cd all-model-swam
chmod +x install.sh
./install.sh
```

What `./install.sh` does:
1. Copies the plugin bundle into `~/.gemini/config/plugins/pal-orchestra/`.
2. Resolves your machine's `uvx` binary path and `PATH` inside `~/.gemini/config/plugins/pal-orchestra/mcp_config.json`.
3. Runs `scripts/sync-catalog.py` to scan `~/.codex/models_cache.json`, detect installed `codex` and `claude` binaries, and generate:
   - `~/.pal/cli_clients/codex.json` (dynamic `model`, `model:effort`, and `model:effort:role` profiles)
   - `~/.pal/cli_clients/claude.json` (`opus`, `sonnet`, `haiku` x `low|medium|high|max` x roles)
   - `~/.pal/catalog.json` (live catalog read by Antigravity pickers)

**After running `./install.sh`:**
1. Reload **Antigravity App** (or refresh Plugins / MCP Servers).
2. Open **Plugins Manager** and confirm **`PAL Orchestra`** is enabled.
3. Open **MCP Servers** and confirm **`pal-orchestra_pal`** exposes `clink`.
4. Type **`/pal`** in chat to open the Master Menu Picker.

---

## Native Slash Commands

| Command | Picker-First (Omit Params) | Fast Path (Direct Execution) | Best Use Cases |
| :--- | :--- | :--- | :--- |
| **`/pal`** | Opens Master Menu Picker listing all 7 actions (`debate`, `pipeline`, `fast-check`, `custom`, `gpt`, `claude`, `config`). | `/pal <task>` opens Master Menu and forwards `<task>` straight to your chosen branch. | When you do not want to remember subcommands or flags. |
| **`/gpt`** | 3-part Picker: Codex Model (from live cache), Reasoning Effort (`low`..`ultra`), Role (`default`, `planner`, `codereviewer`). | `/gpt gpt-6.3-astra:xhigh find race conditions in auth.ts` | Deep debugging, concurrency issues, PR/diff code review, edge-case hunting. |
| **`/claude`** | 3-part Picker: Claude Model (`opus`, `sonnet`, `haiku`), Reasoning Effort (`low`..`max`), Role (`default`, `planner`, `codereviewer`). | `/claude opus:high design multi-tenant DB schema` | System architecture, specs, large refactors, executive writing/proposals. |
| **`/orchestra`** | Picker for mode (`debate`, `pipeline`, `fast-check`, `custom`). Selecting `custom` opens a multi-select model picker. | `/orchestra debate Redis Queue vs Postgres SKIP LOCKED?` | High-stakes architecture decisions, full Plan -> Implement -> Review loops. |
| **`/orchestra-config`** | Action Picker: Show config, Sync live models, Change Orchestrator Mode, Change Default Codex/Claude, Toggle Picker. | `/orchestra-config show`, `/orchestra-config sync`, `/orchestra-config set ...` | Refreshing newly released Codex models or tuning defaults without editing YAML manually. |

---

## Usage Guide (Step-by-Step)

### 1. First-Time Sanity Check (After Reloading Antigravity)
1. Type `/orchestra-config show` in chat to verify that both `codex` and `claude` binaries are detected (`installed: true`) and your default models are loaded.
2. Type `/pal` (with nothing after it) to open the **Master Menu Picker**. If you see all 7 options, everything is wired up.

### 2. Guided Mode (Picker-First: Zero Memorization)
Use this whenever you do not want to remember model IDs, effort flags, or preset names:

- **Not sure which command to use:**
  ```text
  /pal
  ```
  Select an option from the native picker (or pass your prompt right away, for example `/pal check this webhook handler for race conditions`).
- **Ask GPT (Codex) with interactive selection:**
  ```text
  /gpt review the current git diff for edge cases
  ```
  Antigravity opens a 3-part picker: **Model** (default `gpt-6.3-astra (Recommended)`), **Reasoning Effort** (`high (Recommended)`), and **Role** (`default` / `planner` / `codereviewer`). Pick and run.
- **Ask Claude with interactive selection:**
  ```text
  /claude design a multi-tenant Postgres schema for event bookings
  ```
  Pick `opus` / `sonnet` / `haiku`, effort (`low`..`max`), and role (`default` / `planner` / `codereviewer`).
- **Run a multi-model session with interactive selection:**
  ```text
  /orchestra should we migrate from REST to tRPC for this dashboard?
  ```
  Pick `debate`, `pipeline`, `fast-check`, or `custom` (which lets you multi-select any combination of Gemini + Codex + Claude).

### 3. Fast Path Cheatsheet (Skip Pickers, 1-Shot Execution)
When you already know the exact model and reasoning effort, put `<model>:<effort>` (or `<model>:<effort>:<role>`) right after the command:

```text
# Deep debugging with Codex at extra-high reasoning
/gpt gpt-6.3-astra:xhigh find why duplicate rows appear in webhook.ts

# Dedicated PR/diff review with codereviewer prompt
/gpt codex-auto-review:high:codereviewer review my staged changes

# Quick low-quota question on Codex
/gpt gpt-6-luna:low write a strict regex for Vietnamese phone numbers

# Architecture & spec with Claude Opus
/claude opus:high:planner write a migration plan for Next.js App Router

# Clean refactor with Claude Sonnet
/claude sonnet:high refactor checkout.ts to isolate payment verification

# 3-lab independent debate (Gemini + Codex xhigh + Claude Opus)
/orchestra debate Upstash Redis Queue vs Postgres SKIP LOCKED for 5k concurrent check-ins?

# Full 3-stage pipeline (Claude Plan -> Gemini Code -> Codex Review)
/orchestra pipeline add CSV revenue export with date-range filtering

# Quick low-quota cross-check before deploying
/orchestra fast-check audit vercel.json and env vars before production deploy
```

### 4. Follow-Up Turns & Editing Files Directly
- Every `/gpt` and `/claude` response includes a `continuation_id`.
- To continue with the **same** Codex or Claude session without re-explaining context, simply reply in chat (for example: *"ask Codex to apply fix #1 and #2 directly"*). Antigravity passes the `continuation_id` back to `clink`, and the CLI applies edits with native workspace permissions.

### 5. Managing Models & Tuning Orchestrator Settings
Type `/orchestra-config` (empty) to open the **Config Action Picker**, or run subcommands directly:

```text
# View active defaults, task routing, presets, and CLI binary status
/orchestra-config show

# Pull newly released Codex models from ~/.codex/models_cache.json into all pickers
/orchestra-config sync

# Update orchestra.yaml using natural language
/orchestra-config set change default codex effort to medium
/orchestra-config set switch default orchestrator mode to pipeline
```

### 6. When to Use Which Model (Quota Discipline)
- **Use Gemini Native directly:** Repo-wide file searches, routine edits, UI tweaks, running tests, and build checks (fastest, zero ChatGPT/Claude quota burn).
- **Use `/gpt` (Codex):** Hard bugs, race conditions, concurrency/retry logic, diff/PR security review.
- **Use `/claude` (Claude):** Architecture design, technical specs, clean refactors of complex modules, strategy docs/proposals.
- **Use `/orchestra`:** High-regret decisions (DB migrations, auth/payment flows, architecture bets) or end-to-end `pipeline` delivery. Avoid running automated background loops against consumer subscriptions.

### 7. Syncing to Another Machine (e.g., MacBook Air <-> Mac Mini)
```bash
git clone https://github.com/duytruong-lang/all-model-swam.git
cd all-model-swam
./install.sh
```
Then reload Antigravity.

---

## Orchestration Presets (`/orchestra`)

Defined in `orchestra.yaml` and customizable at any time:

1. **`debate` (3-Lab Panel):** Gemini Native + Codex (`gpt-6.3-astra:xhigh`) + Claude (`opus:high`) analyze independently in parallel. Gemini Lead synthesizes a comparison table (**Agreement / Disagreement / Recommended Decision**).
2. **`pipeline` (3-Stage Delivery):**
   - Stage 1 (`plan`): Claude (`opus:high`, `planner`) drafts the technical plan.
   - Stage 2 (`implement`): Gemini Native edits workspace files and runs tests.
   - Stage 3 (`review`): Codex (`gpt-6.3-astra:high`, `codereviewer`) audits the diff and edge cases.
3. **`fast-check` (Quota-Friendly Review):** Gemini Native + Codex (`gpt-6.2-sol:medium`) + Claude (`sonnet:medium`) for quick pre-merge sanity checks.
4. **`custom` (Ad-hoc Squad):** Multi-select any combination of models and reasoning efforts on the fly.

---

## Repository Structure

```text
all-model-swam/
├── install.sh                 # 1-command local installer into ~/.gemini/config/plugins/pal-orchestra/
├── plugin.json                # Antigravity plugin manifest
├── mcp_config.json            # PAL MCP Server config (clink-only, mcp<2 pinned)
├── orchestra.yaml             # Single Source of Truth: defaults, task_routing, presets
├── rules/
│   └── AGENTS.md              # Picker-First, Fast Path, quota & policy guardrails
├── scripts/
│   └── sync-catalog.py        # Zero-dep Python script syncing Codex cache + Claude profiles -> ~/.pal/
└── skills/
    ├── pal/SKILL.md           # /pal master launcher
    ├── gpt/SKILL.md           # /gpt Codex CLI skill
    ├── claude/SKILL.md        # /claude Claude Code CLI skill
    ├── orchestra/SKILL.md     # /orchestra multi-model coordinator
    └── orchestra-config/SKILL.md  # /orchestra-config manager
```

---

## How Model & Reasoning Effort Selection Works

`pal-mcp-server`'s `clink` tool accepts `cli_name` (`codex` or `claude`) and `role` (not a raw `model` flag). To give you full control over every model and reasoning effort without modifying `pal-mcp-server` source code, `scripts/sync-catalog.py` reads `~/.codex/models_cache.json` and writes override configs into `~/.pal/cli_clients/`:

- **Codex (`~/.pal/cli_clients/codex.json`):** Maps roles like `gpt-6.3-astra:xhigh` or `gpt-6.3-astra:high:codereviewer` to:
  ```json
  ["-m", "gpt-6.3-astra", "-c", "model_reasoning_effort=\"xhigh\""]
  ```
- **Claude (`~/.pal/cli_clients/claude.json`):** Maps roles like `opus:high` or `sonnet:medium:planner` to:
  ```json
  ["--model", "opus", "--effort", "high"]
  ```

Whenever OpenAI releases a new Codex model in your subscription, run `/orchestra-config sync` (or `python3 ~/.gemini/config/plugins/pal-orchestra/scripts/sync-catalog.py`) to refresh all pickers in ~1 second.

---

## Troubleshooting & Hard-Won Fixes Included

1. **`AttributeError: 'Server' object has no attribute 'list_tools'` on `pal-mcp-server` boot:**
   - `pal-mcp-server 9.8.2` declares `mcp>=1.0.0` without an upper bound, causing `uvx` to pull `mcp 2.x` which removed `@server.list_tools()`.
   - **Already fixed:** `mcp_config.json` pins `--with "mcp<2"`.
2. **`ValueError: At least one API configuration is required` in clink-only mode:**
   - `pal-mcp-server` checks for at least one provider env var at startup even when all API tools are disabled.
   - **Already fixed:** `mcp_config.json` sets `"CUSTOM_API_URL": "http://127.0.0.1:11434/v1"` and `"CUSTOM_MODEL_NAME": "none-clink-only"` (checked for presence only; makes zero network calls and incurs zero cost).
3. **`Not inside a trusted directory and --skip-git-repo-check was not specified` from `codex exec`:**
   - Happens when invoking `/gpt` from scratch or non-git folders.
   - **Already fixed:** `sync-catalog.py` includes `--skip-git-repo-check` in `codex.json` `additional_args`.
4. **`tool clink is not enabled for server pal-orchestra_pal` in Antigravity:**
   - Declaring `"tools": { "clink": { "eager": true } }` in a local plugin's `mcp_config.json` causes Antigravity to omit `clink` from the `Lazy` tool registry without injecting it as an eager tool.
   - **Already fixed:** `mcp_config.json` omits the `"tools"` block so `clink` loads cleanly as a standard lazy MCP tool.
