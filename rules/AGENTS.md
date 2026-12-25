# PAL Orchestra Rules (Native Subscription-Only)

- Always read `~/.gemini/config/plugins/pal-orchestra/orchestra.yaml` and `~/.pal/catalog.json` before executing `/pal`, `/gpt`, `/claude`, `/orchestra`, or `/orchestra-config`.
- **Picker-First Everywhere**: When a user invokes any `pal-orchestra` command without explicit parameters and `interactive_picker: true`, call `ask_question` with options populated live from `~/.pal/catalog.json` and `orchestra.yaml`. Always place the configured default first, prefixed with `(Recommended)`.
- **Fast Path**: When the user explicitly provides required parameters (for example `/gpt gpt-6.3-astra:xhigh <task>`, `/claude opus:high <task>`, `/orchestra debate <task>`, or `/orchestra-config sync`), skip the picker and execute immediately.
- **Native UI Progress**: During `/orchestra` runs, use `update_steps` to show live progress across stages/models.
- **Quota & Token Discipline**: Pass workspace files by absolute path in `clink`'s `files` parameter rather than pasting full file contents into prompts. Reuse `continuation_id` for follow-up turns with the same Codex or Claude session. Never run background spam loops against subscription CLIs.
- **Policy Guardrail**: Use only PAL MCP `clink` backed by official local `codex` and `claude` CLI binaries. Never extract or proxy OAuth tokens.
