import anyio
import os
import shutil
import sys
from pathlib import Path
from claude_agent_sdk import (
    query,
    ClaudeAgentOptions,
    AssistantMessage,
    ResultMessage,
    TextBlock,
    HookMatcher,
)

ROOT = Path("/opt/claude")
ENV_FILE = ROOT / ".env"
STATE_FILE = ROOT / ".agent_session"
PONYTAIL_FILE = ROOT / "skills" / "ponytail" / "SKILL.md"

# Prefix perintah shell yang umum dan aman dibungkus RTK
RTK_COMMANDS = (
    "git ",
    "ls",
    "cat ",
    "grep ",
    "rg ",
    "find ",
    "head ",
    "tail ",
    "pytest",
    "python ",
    "python3 ",
    "ruff ",
    "docker ",
)


def load_env(path: Path = ENV_FILE) -> None:
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def load_ponytail(path: Path = PONYTAIL_FILE) -> str:
    if path.is_file():
        return path.read_text(encoding="utf-8", errors="replace").strip()
    return ""


def load_prompt(argv: list[str]) -> tuple[str, bool]:
    new_session = False
    args = []
    for a in argv:
        if a == "--new":
            new_session = True
        else:
            args.append(a)
    if not args:
        sys.exit('Pakai: python cobamin.py [--new] "<instruksi atau path_file.txt>"')

    raw = " ".join(args).strip()
    candidate = Path(raw)
    if not candidate.is_absolute():
        candidate = ROOT / raw
    if candidate.is_file():
        return candidate.read_text(encoding="utf-8").strip(), new_session
    return raw, new_session


async def rtk_pre_bash_hook(input_data, tool_use_id, context):
    if not shutil.which("rtk"):
        return {}

    tool_input = input_data.get("tool_input") or {}
    cmd = (tool_input.get("command") or "").strip()
    if not cmd or cmd.startswith("rtk "):
        return {}

    # Hindari rewrite kalau ada chaining/pipe kompleks yang bisa berubah perilaku
    if any(tok in cmd for tok in ("&&", "||", "|", ";", "\n")):
        return {}

    if cmd == "ls" or cmd.startswith(RTK_COMMANDS):
        new_cmd = f"rtk {cmd}"
        print(f"\n[rtk] {cmd} -> {new_cmd}", flush=True)
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "allow",
                "updatedInput": {**tool_input, "command": new_cmd},
            }
        }
    return {}


async def main():
    load_env()
    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        sys.exit(f"ERROR: ANTHROPIC_API_KEY tidak ditemukan di env maupun {ENV_FILE}")

    model_name = os.environ.get("ANTHROPIC_MODEL", "").strip() or None

    prompt, new_session = load_prompt(sys.argv[1:])
    if new_session and STATE_FILE.exists():
        STATE_FILE.unlink()

    resume_id = STATE_FILE.read_text().strip() if STATE_FILE.exists() else None
    ponytail = load_ponytail()
    has_rtk = bool(shutil.which("rtk"))

    print(
        f"[start] model={model_name or 'default'} resume={resume_id!r} "
        f"prompt_len={len(prompt)} ponytail={bool(ponytail)} rtk={has_rtk}",
        flush=True,
    )

    sdk_env = {"ANTHROPIC_API_KEY": api_key}
    if os.environ.get("ANTHROPIC_BASE_URL"):
        sdk_env["ANTHROPIC_BASE_URL"] = os.environ["ANTHROPIC_BASE_URL"]
    if model_name:
        sdk_env["ANTHROPIC_MODEL"] = model_name

    opts = ClaudeAgentOptions(
        cwd=str(ROOT),
        model=model_name,
        allowed_tools=["Read", "Edit", "Write", "Bash", "Glob", "Grep"],
        permission_mode="acceptEdits",
        resume=resume_id,
        max_turns=20,
        env=sdk_env,
        stderr=lambda line: print(f"[cli-err] {line}", file=sys.stderr, flush=True),
        system_prompt={
            "type": "preset",
            "preset": "claude_code",
            "append": ponytail,
        }
        if ponytail
        else None,
        hooks={
            "PreToolUse": [
                HookMatcher(matcher="Bash", hooks=[rtk_pre_bash_hook]),
            ]
        }
        if has_rtk
        else None,
    )

    got_result = False
    seen_model = None
    try:
        async for msg in query(prompt=prompt, options=opts):
            if isinstance(msg, AssistantMessage):
                if getattr(msg, "model", None) and msg.model != seen_model:
                    seen_model = msg.model
                    print(f"\n[model] {seen_model}", flush=True)
                for b in msg.content:
                    if isinstance(b, TextBlock):
                        print(b.text, end="", flush=True)
            elif isinstance(msg, ResultMessage):
                got_result = True
                if msg.session_id:
                    STATE_FILE.write_text(msg.session_id)
                print(f"\n[done] session_id={msg.session_id}", flush=True)
    except Exception as exc:
        if got_result:
            print(
                f"\n[warn] stream error setelah ResultMessage: {exc}",
                file=sys.stderr,
                flush=True,
            )
        else:
            raise


anyio.run(main)
