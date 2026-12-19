# Mini Agent Setup (`/opt/claude`)

Panduan singkat untuk menyiapkan environment, virtual environment, dan menjalankan `mini_agent.py` dengan skill `ponytail`.

## Prasyarat

- Python 3
- Akses `sudo` (untuk membuat direktori `/opt/claude`)
- API Key Anthropic (`ANTHROPIC_API_KEY`)

---

## Step 1: Siapkan Direktori & Virtual Environment

Buat struktur direktori, atur hak akses, lalu buat virtual environment khusus untuk agent dan install dependency `anthropic`.

```bash
sudo mkdir -p /opt/claude/skills/ponytail
sudo chown -R "$USER:$USER" /opt/claude
cd /opt/claude

# Virtualenv khusus agent (jika belum ada)
python3 -m venv /opt/claude/.venv
source /opt/claude/.venv/bin/activate
pip install anthropic
```

---

## Step 2: Siapkan `mini_agent.py`

Letakkan file `mini_agent.py` di dalam direktori `/opt/claude/mini_agent.py`.

Struktur direktori yang diharapkan:

```text
/opt/claude/
├── .venv/
├── mini_agent.py
└── skills/
    └── ponytail/
```

---

## Step 3: Konfigurasi Environment & Jalankan Agent

Aktifkan virtual environment dan atur environment variable yang dibutuhkan.

```bash
source /opt/claude/.venv/bin/activate
export ANTHROPIC_API_KEY="sk-ant-..."

# Opsional: aktifkan jika traffic dilewatkan melalui proxy lokal
export ANTHROPIC_BASE_URL="[http://127.0.0.1:8080](http://127.0.0.1:8080)"
```

### Mode Interaktif

Default menggunakan `--dir /opt/claude` dan `--model claude-sonnet-5-5`:

```bash
python3 /opt/claude/mini_agent.py --ponytail full
```

### Mode Sekali Jalan (One-shot)

Menjalankan tugas spesifik pada sub-folder proyek di dalam `/opt/claude`:

```bash
python3 /opt/claude/mini_agent.py --dir /opt/claude/my-scanner --ponytail ultra "Audit error handling dan jalankan test."
```

---

## Referensi Opsi Umum

| Opsi / Env | Keterangan |
| --- | --- |
| `ANTHROPIC_API_KEY` | API key Anthropic untuk autentikasi |
| `ANTHROPIC_BASE_URL` | Endpoint custom/proxy lokal (opsional) |
| `--dir` | Target direktori kerja (default: `/opt/claude`) |
| `--model` | Model yang digunakan (default: `claude-sonnet-5-5`) |
| `--ponytail` | Mode skill ponytail (contoh: `full`, `ultra`) |
