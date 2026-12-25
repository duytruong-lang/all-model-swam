#!/usr/bin/env python3
"""Sync live model catalogs and generate PAL clink client profiles.

Zero external dependencies. Reads ~/.codex/models_cache.json (with fallback)
and detects installed codex/claude binaries to write:
  - ~/.pal/cli_clients/codex.json
  - ~/.pal/cli_clients/claude.json
  - ~/.pal/catalog.json
"""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()
CODEX_CACHE = HOME / ".codex" / "models_cache.json"
PAL_DIR = HOME / ".pal"
CLI_CLIENTS_DIR = PAL_DIR / "cli_clients"
CATALOG_PATH = PAL_DIR / "catalog.json"

SEARCH_PATH = os.pathsep.join(
    [
        str(HOME / ".local" / "bin"),
        "/opt/homebrew/bin",
        "/usr/local/bin",
        "/usr/bin",
        "/bin",
        os.environ.get("PATH", ""),
    ]
)

PREFERRED_CODEX_ORDER = [
    "gpt-6.3-astra",
    "gpt-6.2-sol",
    "gpt-6.2-astra",
    "gpt-6-luna",
    "codex-auto-review",
]

DEFAULT_CODEX_MODELS = [
    {
        "id": "gpt-6.3-astra",
        "efforts": ["low", "medium", "high", "xhigh", "max", "ultra", "persistent"],
    },
    {
        "id": "gpt-6.2-sol",
        "efforts": ["low", "medium", "high", "xhigh", "max", "ultra"],
    },
    {
        "id": "gpt-6.2-astra",
        "efforts": ["low", "medium", "high", "xhigh", "max", "ultra"],
    },
    {
        "id": "gpt-6-luna",
        "efforts": ["low", "medium", "high", "xhigh", "max"],
    },
    {
        "id": "codex-auto-review",
        "efforts": ["low", "medium", "high", "xhigh", "max"],
    },
]

CLAUDE_MODELS = [
    {"id": "opus", "efforts": ["low", "medium", "high", "max"], "recommended": True},
    {"id": "sonnet", "efforts": ["low", "medium", "high", "max"], "recommended": False},
    {"id": "haiku", "efforts": ["low", "medium", "high", "max"], "recommended": False},
]

ROLE_PROMPTS_CODEX = {
    "default": "systemprompts/clink/default.txt",
    "planner": "systemprompts/clink/default_planner.txt",
    "codereviewer": "systemprompts/clink/codex_codereviewer.txt",
}

ROLE_PROMPTS_CLAUDE = {
    "default": "systemprompts/clink/default.txt",
    "planner": "systemprompts/clink/default_planner.txt",
    "codereviewer": "systemprompts/clink/default_codereviewer.txt",
}


def detect_binary(name: str) -> dict[str, object]:
    path = shutil.which(name, path=SEARCH_PATH)
    return {"installed": bool(path), "path": path}


def load_codex_models() -> tuple[list[dict[str, object]], str]:
    if not CODEX_CACHE.is_file():
        models = [
            {
                "id": m["id"],
                "efforts": list(m["efforts"]),
                "recommended": m["id"] == "gpt-6.3-astra",
            }
            for m in DEFAULT_CODEX_MODELS
        ]
        return models, "fallback"

    try:
        raw = json.loads(CODEX_CACHE.read_text(encoding="utf-8"))
    except Exception:
        models = [
            {
                "id": m["id"],
                "efforts": list(m["efforts"]),
                "recommended": m["id"] == "gpt-6.3-astra",
            }
            for m in DEFAULT_CODEX_MODELS
        ]
        return models, "fallback"

    raw_models = raw.get("models", raw) if isinstance(raw, dict) else raw
    parsed: list[dict[str, object]] = []
    seen: set[str] = set()

    if isinstance(raw_models, list):
        for entry in raw_models:
            if not isinstance(entry, dict):
                continue
            model_id = str(entry.get("slug") or entry.get("id") or entry.get("name") or "").strip()
            if not model_id or model_id in seen:
                continue
            raw_efforts = entry.get("supported_reasoning_levels") or entry.get("reasoning_efforts") or []
            efforts: list[str] = []
            for item in raw_efforts:
                if isinstance(item, dict) and item.get("effort"):
                    eff = str(item["effort"]).strip()
                    if eff and eff not in efforts:
                        efforts.append(eff)
                elif isinstance(item, str):
                    eff = item.strip()
                    if eff and eff not in efforts:
                        efforts.append(eff)
            if not efforts:
                efforts = ["low", "medium", "high", "xhigh"]
            parsed.append({"id": model_id, "efforts": efforts, "recommended": False})
            seen.add(model_id)

    if not parsed:
        models = [
            {
                "id": m["id"],
                "efforts": list(m["efforts"]),
                "recommended": m["id"] == "gpt-6.3-astra",
            }
            for m in DEFAULT_CODEX_MODELS
        ]
        return models, "fallback"

    def sort_key(item: dict[str, object]) -> tuple[int, int, str]:
        mid = str(item["id"])
        if mid in PREFERRED_CODEX_ORDER:
            return (0, PREFERRED_CODEX_ORDER.index(mid), mid)
        return (1, 0, mid)

    parsed.sort(key=sort_key)
    for idx, item in enumerate(parsed):
        item["recommended"] = item["id"] == "gpt-6.3-astra" or (
            idx == 0 and not any(m["id"] == "gpt-6.3-astra" for m in parsed)
        )

    return parsed, str(CODEX_CACHE)


def build_codex_config(models: list[dict[str, object]], binary_info: dict[str, object]) -> dict[str, object]:
    command = str(binary_info["path"]) if binary_info.get("installed") and binary_info.get("path") else "codex"
    roles: dict[str, dict[str, object]] = {
        "default": {
            "prompt_path": ROLE_PROMPTS_CODEX["default"],
            "role_args": [],
        },
        "planner": {
            "prompt_path": ROLE_PROMPTS_CODEX["planner"],
            "role_args": ["-m", "gpt-6.3-astra", "-c", 'model_reasoning_effort="high"'],
        },
        "codereviewer": {
            "prompt_path": ROLE_PROMPTS_CODEX["codereviewer"],
            "role_args": ["-m", "gpt-6.3-astra", "-c", 'model_reasoning_effort="high"'],
        },
    }

    for model in models:
        mid = str(model["id"])
        efforts = [str(e) for e in model["efforts"]]
        default_effort = "high" if "high" in efforts else efforts[0]

        # Bare model alias uses its default effort
        roles[mid] = {
            "prompt_path": ROLE_PROMPTS_CODEX["default"],
            "role_args": ["-m", mid, "-c", f'model_reasoning_effort="{default_effort}"'],
        }

        for eff in efforts:
            args = ["-m", mid, "-c", f'model_reasoning_effort="{eff}"']
            roles[f"{mid}:{eff}"] = {
                "prompt_path": ROLE_PROMPTS_CODEX["default"],
                "role_args": list(args),
            }
            roles[f"{mid}:{eff}:planner"] = {
                "prompt_path": ROLE_PROMPTS_CODEX["planner"],
                "role_args": list(args),
            }
            roles[f"{mid}:{eff}:codereviewer"] = {
                "prompt_path": ROLE_PROMPTS_CODEX["codereviewer"],
                "role_args": list(args),
            }

    return {
        "name": "codex",
        "command": command,
        "additional_args": [
            "--json",
            "--skip-git-repo-check",
            "--dangerously-bypass-approvals-and-sandbox",
        ],
        "env": {},
        "roles": roles,
    }


def build_claude_config(binary_info: dict[str, object]) -> dict[str, object]:
    command = str(binary_info["path"]) if binary_info.get("installed") and binary_info.get("path") else "claude"
    roles: dict[str, dict[str, object]] = {
        "default": {
            "prompt_path": ROLE_PROMPTS_CLAUDE["default"],
            "role_args": ["--model", "sonnet"],
        },
        "planner": {
            "prompt_path": ROLE_PROMPTS_CLAUDE["planner"],
            "role_args": ["--model", "opus"],
        },
        "codereviewer": {
            "prompt_path": ROLE_PROMPTS_CLAUDE["codereviewer"],
            "role_args": ["--model", "sonnet"],
        },
    }

    for model in CLAUDE_MODELS:
        mid = str(model["id"])
        efforts = [str(e) for e in model["efforts"]]

        roles[mid] = {
            "prompt_path": ROLE_PROMPTS_CLAUDE["default"],
            "role_args": ["--model", mid],
        }

        for eff in efforts:
            args = ["--model", mid, "--effort", eff]
            roles[f"{mid}:{eff}"] = {
                "prompt_path": ROLE_PROMPTS_CLAUDE["default"],
                "role_args": list(args),
            }
            roles[f"{mid}:{eff}:planner"] = {
                "prompt_path": ROLE_PROMPTS_CLAUDE["planner"],
                "role_args": list(args),
            }
            roles[f"{mid}:{eff}:codereviewer"] = {
                "prompt_path": ROLE_PROMPTS_CLAUDE["codereviewer"],
                "role_args": list(args),
            }

    return {
        "name": "claude",
        "command": command,
        "additional_args": [
            "--permission-mode",
            "acceptEdits",
        ],
        "env": {},
        "roles": roles,
    }


def write_json(path: Path, data: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    codex_bin = detect_binary("codex")
    claude_bin = detect_binary("claude")
    codex_models, codex_source = load_codex_models()

    codex_cfg = build_codex_config(codex_models, codex_bin)
    claude_cfg = build_claude_config(claude_bin)

    catalog = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "codex_cache_source": codex_source,
        "binaries": {
            "codex": codex_bin,
            "claude": claude_bin,
        },
        "codex": {
            "models": codex_models,
        },
        "claude": {
            "models": CLAUDE_MODELS,
        },
        "roles": ["default", "planner", "codereviewer"],
    }

    write_json(CLI_CLIENTS_DIR / "codex.json", codex_cfg)
    write_json(CLI_CLIENTS_DIR / "claude.json", claude_cfg)
    write_json(CATALOG_PATH, catalog)

    print(
        f"Synced PAL catalog ({codex_source}): "
        f"{len(codex_models)} Codex models ({len(codex_cfg['roles'])} roles), "
        f"{len(CLAUDE_MODELS)} Claude models ({len(claude_cfg['roles'])} roles)."
    )
    print(f"Binaries: codex={codex_bin['installed']} ({codex_bin['path']}), claude={claude_bin['installed']} ({claude_bin['path']})")


if __name__ == "__main__":
    main()
