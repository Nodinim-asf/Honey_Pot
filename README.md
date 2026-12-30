# Honey_Pot

I made a lightweight Python SSH honeypot with `paramiko` and an `argparse` CLI wrapper (`HoneyPotLid.py`). It accepts SSH connections, logs authentication attempts and commands to rotating files, and drops clients into an emulated `corporate-jumpbox2` shell.
Made with assistance from, Grant Collins; Build a Honeypot to Trap Hackers & Bots in Python (Crash Course) on youtube.

> **Status:** Work in progress (first GitHub project). The Flask web honeypot (`HoneyPotBlue.py`) is currently an unimplemented stub, and public VPS deployment is deferred for now.

## Features
- **Threaded SSH server (`HoneyPot.py`):** Handles concurrent connections using Python `socket` and `threading`.
- **Emulated shell:** Responds to common reconnaissance commands (`pwd`, `whoami`, `ls`, `id`, `uname`, `ps`, `env`, `df`, `cat`, etc.) inside a fake jumpbox environment.
- **CLI wrapper (`HoneyPotLid.py`):** Configure bind address, port, credentials, and mode via command-line flags.
- **Rotating logs:** Records auth attempts (`nets.log`) and shell commands (`cmd_nets.log`) with `RotatingFileHandler`.

## Setup

1. Create and activate a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt

## What i learned
- Iplementing an SSH server interface and channel/PTY handling with paramiko.
- Isolating Python dependencies with .venv and managing secrets/logs properly with .gitignore.
- Structuring a multi-file CLI with argparse and handling GitHub email privacy (GH007) with noreply addresses.
- Evaluating deployment trade-offs (localhost vs. tunneling vs. disposable cloud VMs).