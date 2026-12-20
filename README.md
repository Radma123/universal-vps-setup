# Universal VPS Setup

![Ansible](https://img.shields.io/badge/Ansible-EE0000?style=for-the-badge&logo=ansible&logoColor=white)
![Ubuntu](https://img.shields.io/badge/Ubuntu-E95420?style=for-the-badge&logo=ubuntu&logoColor=white)
![Debian](https://img.shields.io/badge/Debian-A81D33?style=for-the-badge&logo=debian&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

Ansible-based toolkit for fast, repeatable Ubuntu/Debian VPS provisioning.

## Requirements

- **Target VPS:** Ubuntu or Debian
- **Control machine:** macOS, Linux, or Windows (WSL2)
- **Python:** 3.12+ (for the latest `ansible` package)

## Architecture

One control machine can manage multiple servers using shared defaults (`inventory/group_vars/all.yml`) and isolated per-server inventories (gitignored):

```mermaid
flowchart LR
    subgraph control["Control Machine (macOS / Linux / WSL)"]
        defaults["group_vars/all.yml (shared defaults)"]
        inv1["inventory/personal.yml"]
        inv2["inventory/prod.yml"]
        invLocal["inventory/local.yml"]
        defaults --> inv1
        defaults --> inv2
        defaults --> invLocal
    end

    inv1 -->|"SSH (key / password)"| vps1["Personal VPS (Ubuntu / Debian)"]
    inv2 -->|"SSH (key / password)"| vps2["Production VPS (Ubuntu / Debian)"]
    invLocal -->|"local"| local["Local Machine (info only)"]
```

## Capabilities

- `roles/info` — Gather and display system hardware/OS information
- `roles/preflight` — Validate OS, settings, SSH key files, and guard against SSH lockout
- `roles/users` — Create an admin user (optional `sudo`) and deploy SSH keys for admin and/or `root`
- `roles/ssh` — Harden `/etc/ssh/sshd_config` with config validation and backup
- `roles/fail2ban` — Enable the `sshd` jail to block SSH brute-force attacks
- `roles/swap` — Create and persist a swap file (`enabled` / `auto` / `disabled`)
- `roles/zram` — Configure compressed RAM swap via `zram-tools` (`enabled` / `auto` / `disabled`)
- `roles/docker` — Install Docker Engine (standard or Rootless) with Compose and Buildx plugins

## Quick Start

### macOS

```bash
git clone https://github.com/Radma123/universal-vps-setup.git
cd universal-vps-setup
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt

# Optional: only needed if you connect with PASS=1 (SSH password auth)
brew install hudochenkov/sshpass/sshpass
```

### Linux / WSL2 (Ubuntu / Debian)

```bash
sudo apt update
sudo apt install -y git make python3-venv python3-pip openssh-client sshpass

git clone https://github.com/Radma123/universal-vps-setup.git
cd universal-vps-setup
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## Configuration

### Option A — Interactive wizard

```bash
make init
```

### Option B — Manual setup

```bash
cp inventory/example.yml inventory/personal.yml
```

- Shared defaults are stored in `inventory/group_vars/all.yml`.
- Per-server connection details and overrides are stored in `inventory/<name>.yml` (ignored by Git).

## Command steps & meaning

| Step | Command | What to check |
| --- | --- | --- |
| 1 | `make info SERVER=personal` | Optionally confirm the server's OS and hardware. |
| 2 | `make check SERVER=personal` | Check OS compatibility, configuration and local SSH key files. |
| 3 | `make bootstrap SERVER=personal` | Create the configured administrator and install SSH keys. Set a password for the new account when prompted. |
| 4 | `make verify SERVER=personal` | Confirm the expected username and sudo access. Enter the administrator's sudo password at the `BECOME password` prompt. |
| 5 | `make plan SERVER=personal` | Review the proposed changes in Ansible check mode. |
| 6 | `make apply SERVER=personal` | Apply the selected components and SSH settings. |

If the initial SSH login uses a password, append `PASS=1` to steps 1–3. Omit it from step 4 onward if the administrator uses an SSH key.

Keep a backup session open while applying SSH changes. Afterward, open a fresh SSH connection as the administrator and run `sudo whoami`. Confirm it prints `root` before closing the backup session.

## Raw Commands

### Option A — Via Make

```bash
make info      SERVER=personal [PASS=1]
make check     SERVER=personal [PASS=1]
make bootstrap SERVER=personal [PASS=1]
make verify    SERVER=personal [PASS=1]
make plan      SERVER=personal [PASS=1]
make apply     SERVER=personal [PASS=1]
make syntax
```

### Option B — Direct `ansible-playbook`

```bash
ansible-playbook playbooks/info.yml      -i inventory/personal.yml [-k]
ansible-playbook playbooks/check.yml     -i inventory/personal.yml [-k]
ansible-playbook playbooks/bootstrap.yml -i inventory/personal.yml [-k]
ansible-playbook playbooks/verify.yml    -i inventory/personal.yml -K [-k]
ansible-playbook playbooks/setup.yml     -i inventory/personal.yml -K --check [-k]
ansible-playbook playbooks/setup.yml     -i inventory/personal.yml -K [-k]
```

- Pass `PASS=1` (or `-k`) when using SSH password authentication (requires `sshpass` on the control machine).
- `-K` prompts for the `sudo` password.
- Test locally without a VPS: `make info SERVER=local` or `ansible-playbook playbooks/info.yml -i inventory/local.yml`.

> **Safety note:** Enable `ssh_hardening_enabled: true` only after `make verify` succeeds and while keeping a backup SSH session (or provider console) open.
