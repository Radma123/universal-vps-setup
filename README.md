# Universal VPS Setup

Universal Ansible-based script for fast setupping your VPS !!!

## Requirements:
- Ubuntu, Debian
- MacOS, Linux, WSL to use Ansible playbooks
- Python >= 3.X

## Can be used on:
тут дерево типа с разными конфигами из invenotry на впсках или локально 

## Capabilities
- ( roles/info ) Gathering you system info
- ( roles/ssh ) Configuring your SSH config
- ( roles/users ) Creating new Admin or basic user
- ( roles/swap ) Adjusting swap
- ( roles/zram ) Adjusting zram
- ( roles/fail2ban ) enabling different jail against DDoS and more
- ( roles/docker ) installing whole docker
- ( roles/preflight ) Minor pre checks for config sanity


## Quick start

### MacOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## Подготовка

Создать inventory интерактивно:

```bash
make init
```

Либо скопировать шаблон вручную:

```bash
cp inventory/example.yml inventory/personal.yml
```

- Общие дефолты хранятся в `inventory/group_vars/all.yml`.
- Параметры конкретного сервера — в `inventory/<name>.yml` (игнорируется Git).

## All commands

```bash
make info      SERVER=personal [PASS=1]
make check     SERVER=personal [PASS=1]
make bootstrap SERVER=personal [PASS=1]
make verify    SERVER=personal [PASS=1]
make plan      SERVER=personal [PASS=1]
make apply     SERVER=personal [PASS=1]
make syntax
```

enter `PASS=1` if you using pass authentification via SSH ( may need `sshpass` on local machine).
