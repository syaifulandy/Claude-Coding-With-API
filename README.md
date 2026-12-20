```markdown
# Claude Agent SDK Orchestrator (`cobamin.py`)

Runner Python berbasis `claude-agent-sdk` untuk menjalankan agen secara persisten di `/opt/claude`, dengan dukungan file prompt, resume session, injeksi aturan **Ponytail**, dan hook **RTK** pada perintah `Bash`.

## Prerequisites

- **OS:** Linux (diuji di Kali Linux) / macOS
- **Python:** 3.10+ (environment aktif memakai Python 3.14)
- **Kredensial:** `ANTHROPIC_API_KEY` (kredit Claude Platform / API)
- **Opsional:**
  - `rtk` di `PATH` untuk kompresi output perintah shell
  - File aturan Ponytail di `skills/ponytail/SKILL.md`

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

Taruh aturan sistem di `skills/ponytail/SKILL.md`. Script otomatis membacanya dan meng-append ke `system_prompt` (`preset: "claude_code"`).

```bash
mkdir -p /opt/claude/skills/ponytail
# letakkan SKILL.md di /opt/claude/skills/ponytail/SKILL.md

```

### 2. RTK (Rust Token Killer)

Pastikan binary `rtk` terpasang dan terbaca di `PATH`:

```bash
which rtk && rtk --version

```

Hook `PreToolUse` pada `Bash` akan me-rewrite perintah tunggal yang cocok (seperti `ls`, `git`, `pytest`, `rg`, `docker`) ke `rtk <cmd>` dan melewati perintah chaining/pipe kompleks (`&&`, `||`, `|`, `;`).

## Konfigurasi `.env`

Buat `/opt/claude/.env` (1 baris utuh, tanpa kutip terpotong):

```env
ANTHROPIC_API_KEY=sk-ant-...
# Opsional:
# ANTHROPIC_BASE_URL=[https://api.anthropic.com](https://api.anthropic.com)

```

## Cara Pakai

```bash
source /opt/claude/.venv/bin/activate

# Prompt langsung (resume otomatis dari .agent_session jika ada)
python3 cobamin.py "Audit struktur repo lalu tulis ARCHITECTURE.md"

# Baca prompt dari file (relatif ke /opt/claude atau path absolut)
python3 cobamin.py promptcredshunter.txt

# Mulai session baru (menghapus .agent_session lama)
python3 cobamin.py --new "Cek isi /opt/claude dengan ls lalu balas OK."

```

## State & Session

* **Session ID aktif:** `/opt/claude/.agent_session`
* **Riwayat transcript SDK:** `~/.claude/projects/<encoded-cwd>/<sessionId>.jsonl`
* **Balik ke session lama:** timpa isi `.agent_session` dengan ID `.jsonl` yang diinginkan, lalu jalankan tanpa `--new`.

## Troubleshooting Singkat

* **`ModuleNotFoundError: No module named 'claude_agent_sdk'`:** pastikan memakai `/opt/claude/.venv/bin/python3`.
* **`Not logged in · Please run /login`:** cek isi/format `.env` dan pastikan `ANTHROPIC_API_KEY` valid serta diteruskan ke `ClaudeAgentOptions(env=...)`.
* **Terlihat menggantung:** cek `rtk` atau proses CLI yang menunggu input, lalu uji dengan `--new`.

```

```
