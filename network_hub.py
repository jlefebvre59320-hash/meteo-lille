#!/usr/bin/env python3
"""NetworkHub: launcher orienté réseau pour outils externes.

Permet de centraliser le lancement d'outils comme PowerShell, PuTTY,
Wireshark, Nmap, etc. via des profils JSON.
"""

from __future__ import annotations

import argparse
import json
import shlex
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

DEFAULT_CONFIG_PATH = Path("network_tools.json")


@dataclass
class Tool:
    """Définit un outil externe pilotable par le hub."""

    name: str
    command: str
    description: str


class ConfigError(Exception):
    """Erreur de configuration lisible pour l'utilisateur."""


def load_tools(config_path: Path) -> list[Tool]:
    if not config_path.exists():
        raise ConfigError(
            f"Fichier de configuration introuvable: {config_path}. "
            "Copiez network_tools.example.json et adaptez vos chemins."
        )

    try:
        raw_data = json.loads(config_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"JSON invalide dans {config_path}: {exc}") from exc

    if not isinstance(raw_data, list):
        raise ConfigError("Le fichier de configuration doit contenir une liste d'objets.")

    tools: list[Tool] = []
    for idx, item in enumerate(raw_data, start=1):
        if not isinstance(item, dict):
            raise ConfigError(f"Entrée #{idx} invalide: objet attendu.")

        try:
            name = str(item["name"]).strip()
            command = str(item["command"]).strip()
            description = str(item.get("description", "")).strip()
        except KeyError as exc:
            raise ConfigError(f"Entrée #{idx} incomplète, champ manquant: {exc}") from exc

        if not name or not command:
            raise ConfigError(f"Entrée #{idx}: 'name' et 'command' sont obligatoires.")

        tools.append(Tool(name=name, command=command, description=description))

    return tools


def list_tools(tools: list[Tool]) -> None:
    print("Outils disponibles:\n")
    for tool in tools:
        desc = f" — {tool.description}" if tool.description else ""
        print(f"- {tool.name}: {tool.command}{desc}")


def run_tool(tools: list[Tool], name: str, extra_args: list[str]) -> int:
    selected = next((tool for tool in tools if tool.name.lower() == name.lower()), None)
    if not selected:
        print(f"Outil introuvable: {name}")
        print("Utilisez --list pour voir les outils disponibles.")
        return 1

    command_parts = shlex.split(selected.command)
    final_cmd = command_parts + extra_args

    print(f"Lancement: {' '.join(shlex.quote(part) for part in final_cmd)}")

    try:
        result = subprocess.run(final_cmd, check=False)
    except FileNotFoundError:
        print(
            "Impossible d'exécuter la commande: binaire introuvable. "
            "Vérifiez le PATH ou utilisez un chemin absolu."
        )
        return 1

    return result.returncode


def save_sample_config(path: Path) -> None:
    sample: list[dict[str, Any]] = [
        {
            "name": "powershell",
            "command": "pwsh",
            "description": "Shell PowerShell moderne",
        },
        {
            "name": "putty-lab",
            "command": "putty -ssh admin@192.168.1.10 -P 22",
            "description": "Accès SSH au routeur de labo",
        },
        {
            "name": "nmap-fast",
            "command": "nmap -sS -T4 192.168.1.0/24",
            "description": "Scan réseau rapide",
        },
    ]
    path.write_text(json.dumps(sample, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Exemple de configuration écrit dans {path}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Hub d'outils réseau: centralise le lancement de PowerShell, PuTTY "
            "et autres utilitaires via un seul point d'entrée."
        )
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_CONFIG_PATH,
        help="Chemin du fichier JSON des outils (défaut: network_tools.json).",
    )
    parser.add_argument("--list", action="store_true", help="Lister les outils disponibles.")
    parser.add_argument(
        "--init-config",
        action="store_true",
        help="Créer un fichier d'exemple network_tools.json.",
    )
    parser.add_argument("tool", nargs="?", help="Nom de l'outil à lancer.")
    parser.add_argument(
        "tool_args",
        nargs=argparse.REMAINDER,
        help="Arguments supplémentaires passés à l'outil sélectionné.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.init_config:
        save_sample_config(args.config)
        return 0

    try:
        tools = load_tools(args.config)
    except ConfigError as exc:
        print(f"Erreur: {exc}")
        return 1

    if args.list:
        list_tools(tools)
        return 0

    if not args.tool:
        parser.print_help()
        return 0

    extra_args = args.tool_args
    if extra_args and extra_args[0] == "--":
        extra_args = extra_args[1:]

    return run_tool(tools, args.tool, extra_args)


if __name__ == "__main__":
    raise SystemExit(main())
