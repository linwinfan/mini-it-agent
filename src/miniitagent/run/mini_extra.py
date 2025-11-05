#!/usr/bin/env python3

import sys
from importlib import import_module

from rich.console import Console

subcommands = [
    ("minisweagent.run.extra.config", ["config"], "管理全局配置文件"),
    ("minisweagent.run.inspector", ["inspect", "i", "inspector"], "运行轨迹查看器（浏览轨迹）"),
    ("minisweagent.run.github_issue", ["github-issue", "gh"], "在 GitHub issue 上运行"),
    ("minisweagent.run.extra.swebench", ["swebench"], "在 SWE-bench 上进行评估（批量模式）"),
    ("minisweagent.run.extra.swebench_single", ["swebench-single"], "在 SWE-bench 上进行评估（单实例模式）"),
]


def get_docstring() -> str:
    lines = [
        "这是 mini-IT-agent 所有额外命令的[yellow]核心入口点[/yellow]。",
        "",
        "Available sub-commands:",
        "",
    ]
    for _, aliases, description in subcommands:
        alias_text = " or ".join(f"[bold green]{alias}[/bold green]" for alias in aliases)
        lines.append(f"  {alias_text}: {description}")
    return "\n".join(lines)


def main():
    args = sys.argv[1:]

    if len(args) == 0 or len(args) == 1 and args[0] in ["-h", "--help"]:
        return Console().print(get_docstring())

    for module_path, aliases, _ in subcommands:
        if args[0] in aliases:
            return import_module(module_path).app(args[1:], prog_name=f"mini-extra {aliases[0]}")

    return Console().print(get_docstring())


if __name__ == "__main__":
    main()
