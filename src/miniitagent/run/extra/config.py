"""Utility to manage the global config file.

You can also directly edit the `.env` file in the config directory.

It is located at [bold green]{global_config_file}[/bold green].
"""

import os
import subprocess

from dotenv import set_key, unset_key
from prompt_toolkit import prompt
from rich.console import Console
from rich.rule import Rule
from typer import Argument, Typer

from miniitagent import global_config_file

app = Typer(
    help=__doc__.format(global_config_file=global_config_file),  # type: ignore
    no_args_is_help=True,
    rich_markup_mode="rich",
    add_completion=False,
)
console = Console(highlight=False)


_SETUP_HELP = """要开始使用，我们需要设置您的全局配置文件。

您可以手动编辑它。

此设置将询问您的模型和 API 密钥。

以下是一些流行的模型和所需的 API 密钥：

[bold green]anthropic/claude-sonnet-4-5-20250929[/bold green] ([bold green]ANTHROPIC_API_KEY[/bold green])
[bold green]openai/gpt-5[/bold green] or [bold green]openai/gpt-5-mini[/bold green] ([bold green]OPENAI_API_KEY[/bold green])
[bold green]gemini/gemini-2.5-pro[/bold green] ([bold green]GEMINI_API_KEY[/bold green])

[bold]注意：请始终在模型名称中包含提供商。[/bold]

[bold yellow]您可以将任何设置留空以跳过它。[/bold yellow]

更多信息请联系开发者。
"""


def configure_if_first_time():
    if not os.getenv("MITA_CONFIGURED"):
        console.print(Rule())
        setup()
        console.print(Rule())


@app.command()
def setup():
    """Setup the global config file."""
    console.print(_SETUP_HELP.format(global_config_file=global_config_file))
    default_model = prompt(
        "输入默认信模型名称 (e.g., anthropic/claude-sonnet-4-5-20250929): ",
        default=os.getenv("MITA_MODEL_NAME", ""),
    ).strip()
    if default_model:
        set_key(global_config_file, "MITA_MODEL_NAME", default_model)
    console.print(
        "[bold yellow]如果你已经将 API 密钥设置为环境变量，可以忽略下一个问题。[/bold yellow]"
    )
    key_name = prompt("请输入你的 API 密钥名称 (e.g., ANTHROPIC_API_KEY): ").strip()
    key_value = None
    if key_name:
        key_value = prompt("请输入你的 API 密钥值 (e.g., sk-1234567890): ", default=os.getenv(key_name, "")).strip()
        if key_value:
            set_key(global_config_file, key_name, key_value)
    if not key_value:
        console.print(
            "[bold red]API 密钥设置未完成。[/bold red]如果你已将密钥配置为环境变量，这完全没问题。"
        )
    set_key(global_config_file, "MITA_CONFIGURED", "true")
    console.print(
        f"\n[bold yellow]配置已完成。[/bold yellow]如需重新配置，请删除或直接修改 [bold green]{global_config_file}[/bold green]。"
    )
    # console.print(
    #     "\n[bold yellow]配置已完成。[/bold yellow]如需重新配置，请运行 [bold green]mini-extra config setup[/bold green]。"
    # )


@app.command()
def set(
    key: str | None = Argument(None, help="要设置的键"),
    value: str | None = Argument(None, help="要设置的值"),
):
    """在全局配置文件中设置一个键值对。"""
    if key is None:
        key = prompt("请输入要设置的键：")
    if value is None:
        value = prompt(f"请输入 {key} 的值：")
    set_key(global_config_file, key, value)


@app.command()
def unset(key: str | None = Argument(None, help="要取消设置的键")):
    """在全局配置文件中取消设置（删除）一个键。"""
    if key is None:
        key = prompt("请输入要取消设置的键：")
    unset_key(global_config_file, key)


@app.command()
def edit():
    """编辑全局配置文件。"""
    editor = os.getenv("EDITOR", "nano")
    subprocess.run([editor, global_config_file])


if __name__ == "__main__":
    app()
