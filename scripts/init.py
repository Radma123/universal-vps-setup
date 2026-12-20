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


def configure_ssh(host: dict) -> None:
    host["ssh_hardening_enabled"] = confirm("Настроить правила входа по SSH при make apply?")
    if not host["ssh_hardening_enabled"]:
        return

    while True:
        root_login = questionary.select(
            "Вход под root по SSH",
            choices=[
                questionary.Choice("Запретить полностью", value="no"),
                questionary.Choice("Разрешить только по ключу", value="prohibit-password"),
                questionary.Choice("Разрешить по общим правилам", value="yes"),
            ],
        ).ask()
        if root_login is None:
            raise SystemExit("Отменено.")
        if root_login == "no" and not host.get("admin_sudo"):
            print("[yellow]Для запрета входа root нужен отдельный администратор с sudo.[/yellow]")
            continue

        password = confirm("Разрешить вход по паролю и интерактивную аутентификацию SSH?")
        admin_access = host.get("admin_sudo") and (host.get("admin_ssh_key_enabled") or password)
        root_access = root_login != "no" and (
            host.get("root_ssh_key_enabled") or (root_login == "yes" and password)
        )
        if admin_access or root_access:
            host["ssh_permit_root_login"] = root_login
            host["ssh_password_authentication"] = password
            return
        print("[yellow]Нет способа входа с правами администратора. Измени правила или добавь ключ через make init.[/yellow]")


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

    admin_enabled = confirm("Создать отдельного пользователя-админа?", default=True)
    host["admin_enabled"] = admin_enabled
    if admin_enabled:
        host["admin_username"] = ask("Имя нового пользователя", "vpsadmin")
        host["admin_sudo"] = confirm("Выдать sudo?", default=True)
        host["admin_ssh_key_enabled"] = confirm("Добавить SSH-ключ админу?", default=True)
        if host["admin_ssh_key_enabled"]:
            key = ask("Приватный ключ админа", default_key)
            host["admin_private_key_file"] = key
            host["admin_public_key_file"] = ask("Публичный ключ админа", f"{key}.pub")

    if confirm("Добавить SSH-ключ для root?", default=False):
        host["root_ssh_key_enabled"] = True
        host["root_public_key_file"] = ask("Публичный ключ для root", f"{default_key}.pub")

    configure_ssh(host)

    selected = questionary.checkbox(
        "Выберите компоненты",
        choices=["fail2ban", "swap", "zram", "docker"],
    ).ask()
    if selected is None:
        raise SystemExit("Отменено.")

    if "fail2ban" in selected:
        host["fail2ban_enabled"] = True
    if "swap" in selected:
        host["swap_mode"] = "enabled"
    if "zram" in selected:
        host["zram_mode"] = "enabled"
    if "docker" in selected:
        host["docker_enabled"] = True
        host["docker_rootless"] = confirm("Использовать Rootless Docker?", default=False)

    config = {"all": {"hosts": {"vps": host}}}
    with path.open("x") as stream:
        yaml.safe_dump(config, stream, sort_keys=False, allow_unicode=True)

    print(f"[green]Создан[/green] inventory/{path.name}")
    if not use_key:
        print(f"Первый запуск с паролем: [bold]make bootstrap SERVER={name} PASS=1[/bold]")


if __name__ == "__main__":
    main()
