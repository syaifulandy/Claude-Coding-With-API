# Claude Agent Runner (`agent_runner.py`)

Runner Python berbasis `claude-agent-sdk` untuk menjalankan agen secara persisten di `/opt/claude`, dengan dukungan file prompt, resume session, injeksi aturan **Ponytail**, dan hook **RTK** pada perintah `Bash`.

## Prerequisites

- **OS:** Linux (diuji di Kali Linux) / macOS
- **Python:** 3.10+ (environment aktif memakai Python 3.14)
- **Kredensial:** `ANTHROPIC_API_KEY` (kredit Claude Platform / API)
- **Opsional:** `rtk` di `PATH` dan aturan Ponytail di `skills/ponytail/SKILL.md`

## Setup Virtualenv & Dependencies

```bash
cd /opt/claude
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install claude-agent-sdk anyio

```

## Siapkan Ponytail & RTK

### 1. Ponytail

```bash
mkdir -p /opt/claude/skills/ponytail
# taruh SKILL.md di /opt/claude/skills/ponytail/SKILL.md

```

### 2. RTK (Rust Token Killer)

```bash
curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/master/install.sh | sh
which rtk && rtk --version

```

Hook `PreToolUse` pada `Bash` akan me-rewrite perintah tunggal yang cocok (`ls`, `git`, `pytest`, `rg`, `docker`) ke `rtk <cmd>` dan melewati perintah chaining/pipe (`&&`, `||`, `|`, `;`).

## Konfigurasi `.env`

```env
ANTHROPIC_API_KEY=sk-ant-...
# ANTHROPIC_BASE_URL=[https://api.anthropic.com](https://api.anthropic.com)
# ANTHROPIC_MODEL=claude-sonnet-5-6

```

## Cara Pakai

```bash
source /opt/claude/.venv/bin/activate

python3 agent_runner.py "Audit struktur repo lalu tulis ARCHITECTURE.md"
python3 agent_runner.py promptcredshunter.txt
python3 agent_runner.py --new "Cek isi /opt/claude dengan ls lalu balas OK."

```

## State & Session

* **Session ID aktif:** `/opt/claude/.agent_session`
* **Riwayat transcript SDK:** `~/.claude/projects/<encoded-cwd>/<sessionId>.jsonl`
* **Balik ke session lama:** timpa isi `.agent_session` dengan ID `.jsonl` target, lalu jalankan tanpa `--new`.

## Troubleshooting Singkat

* **`ModuleNotFoundError: No module named 'claude_agent_sdk'`:** pakai `/opt/claude/.venv/bin/python3`.
* **`Not logged in · Please run /login`:** cek format `.env` dan pastikan `ANTHROPIC_API_KEY` terkirim ke `ClaudeAgentOptions(env=...)`.
* **Terlihat menggantung:** cek `rtk` atau proses CLI yang menunggu input, lalu uji dengan `--new`.
