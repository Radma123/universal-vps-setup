from pathlib import Path
import re
import questionary
import yaml
from rich import print

INVENTORY = Path(__file__).resolve().parents[1] / "inventory"


def ask(label: str, default: str = "") -> str:
    value = questionary.text(label, default=default).ask()
    if not value or not value.strip():
        raise SystemExit("Отменено.")
    return value.strip()


def confirm(label: str, default: bool = False) -> bool:
    value = questionary.confirm(label, default=default).ask()
    if value is None:
        raise SystemExit("Отменено.")
    return value


def main() -> None:
    name = ask("Имя сервера (inventory)", "personal")
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
        raise SystemExit("Недопустимое имя файла.")

    path = INVENTORY / f"{name}.yml"
    if path.exists():
        raise SystemExit(f"Файл {path.name} уже существует.")

    host: dict = {
        "ansible_host": ask("IP или домен"),
        "ansible_user": ask("Первоначальный пользователь", "root"),
    }

    port = ask("Порт SSH", "22")
    if not port.isdecimal() or not 1 <= int(port) <= 65535:
        raise SystemExit("Недопустимый порт.")
    if int(port) != 22:
        host["ansible_port"] = int(port)

    use_key = confirm("Первое подключение по SSH-ключу?", default=True)
    default_key = "~/.ssh/id_ed25519"
    if use_key:
        default_key = ask("Приватный ключ для входа", default_key)
        host["ansible_ssh_private_key_file"] = default_key

    vars_: dict = {}

    admin_enabled = confirm("Создать отдельного пользователя-админа?", default=True)
    vars_["admin_enabled"] = admin_enabled
    if admin_enabled:
        vars_["admin_username"] = ask("Имя нового пользователя", "vpsadmin")
        vars_["admin_sudo"] = confirm("Выдать sudo?", default=True)
        vars_["admin_ssh_key_enabled"] = confirm("Добавить SSH-ключ админу?", default=True)
        if vars_["admin_ssh_key_enabled"]:
            key = ask("Приватный ключ админа", default_key)
            vars_["admin_private_key_file"] = key
            vars_["admin_public_key_file"] = ask("Публичный ключ админа", f"{key}.pub")

    if confirm("Добавить SSH-ключ для root?", default=False):
        vars_["root_ssh_key_enabled"] = True
        vars_["root_public_key_file"] = ask("Публичный ключ для root", f"{default_key}.pub")

    selected = questionary.checkbox(
        "Выберите компоненты",
        choices=["fail2ban", "swap", "zram", "docker"],
    ).ask()
    if selected is None:
        raise SystemExit("Отменено.")

    if "fail2ban" in selected:
        vars_["fail2ban_enabled"] = True
    if "swap" in selected:
        vars_["swap_mode"] = "enabled"
    if "zram" in selected:
        vars_["zram_mode"] = "enabled"
    if "docker" in selected:
        vars_["docker_enabled"] = True
        vars_["docker_rootless"] = confirm("Использовать Rootless Docker?", default=False)

    config = {"all": {"hosts": {"vps": host}, "vars": vars_}}
    with path.open("x") as stream:
        yaml.safe_dump(config, stream, sort_keys=False, allow_unicode=True)

    print(f"[green]Создан[/green] inventory/{path.name}")
    if not use_key:
        print(f"Первый запуск с паролем: [bold]make bootstrap SERVER={name} PASS=1[/bold]")


if __name__ == "__main__":
    main()
