#!/usr/bin/env python3

"""Run mini-IT-agent in your local environment. This is the default executable `mini`."""
# Read this first: https://mini-swe-agent.com/latest/usage/mini/  (usage)

import os
import traceback
from pathlib import Path
from typing import Any

import typer
import yaml
from prompt_toolkit.formatted_text import HTML
from prompt_toolkit.history import FileHistory
from prompt_toolkit.shortcuts import PromptSession
from rich.console import Console

from miniitagent import global_config_dir
from miniitagent.agents.interactive import InteractiveAgent
from miniitagent.agents.interactive_textual import TextualAgent
from miniitagent.config import builtin_config_dir, get_config_path
from miniitagent.environments.local import LocalEnvironment
from miniitagent.models import get_model
from miniitagent.run.extra.config import configure_if_first_time
from miniitagent.run.utils.save import save_traj
from miniitagent.utils.log import logger
from miniitagent.utils.i18n import _

DEFAULT_CONFIG = Path(os.getenv("MITA_MINI_CONFIG_PATH", builtin_config_dir / "yw_zh.yaml"))
DEFAULT_OUTPUT = global_config_dir / "last_mini_run.traj.json"
console = Console(highlight=False)
app = typer.Typer(rich_markup_mode="rich")
prompt_session = PromptSession(history=FileHistory(global_config_dir / "mini_task_history.txt"))
_HELP_TEXT = _("""在本地环境中运行 mini-IT-agent。

[not dim]
提供两种不同的用户界面：

[bold green]mini[/bold green] 简洁的 REPL 风格交互界面
[bold green]mini -v[/bold green] 分页式界面（基于 Textual）

更多使用信息请见：[bold green]用户操作手册[/bold green]
[/not dim]
""")


# fmt: off
@app.command(help=_HELP_TEXT)
def main(
    visual: bool = typer.Option(False, "-v", "--visual", help="根据环境变量 MITA_VISUAL_MODE_DEFAULT 的设置，切换分页式用户界面（Textual）",),
    model_name: str | None = typer.Option(None, "-m", "--model", help="要使用的模型名称",),
    model_class: str | None = typer.Option(None, "--model-class", help="要使用的模型类（例如 'anthropic' 或 'minisweagent.models.anthropic.AnthropicModel'）", rich_help_panel="高级选项"),
    task: str | None = typer.Option(None, "-t", "--task", help="任务或问题描述", show_default=False),
    yolo: bool = typer.Option(False, "-y", "--yolo", help="以无确认模式运行（自动执行所有操作）"),
    cost_limit: float | None = typer.Option(None, "-l", "--cost-limit", help="费用上限。设为 0 表示禁用费用限制。"),
    config_spec: Path = typer.Option(DEFAULT_CONFIG, "-c", "--config", help="配置文件路径"),
    output: Path | None = typer.Option(DEFAULT_OUTPUT, "-o", "--output", help="输出轨迹文件路径"),
    exit_immediately: bool = typer.Option(False, "--exit-immediately", help="当智能体完成任务时立即退出，不再提示用户确认。", rich_help_panel="高级选项"),
) -> Any:
    # fmt: on
    configure_if_first_time()
    config_path = get_config_path(config_spec)
    console.print(_("Loading agent config from '{config_path}'").format(config_path=config_path))
    # 使用UTF-8编码读取配置文件，支持中文
    config = yaml.safe_load(config_path.read_text(encoding='utf-8'))

    if not task:
        console.print("[bold yellow]"+_("What do you want to do?"))
        task = prompt_session.prompt(
            "",
            multiline=True,
            bottom_toolbar=HTML(
                "提交任务: <b fg='yellow' bg='black'>Esc+Enter</b> | "
                "查看历史任历: <b fg='yellow' bg='black'>Arrow Up/Down</b> | "
                "搜索历史任务: <b fg='yellow' bg='black'>Ctrl+R</b>"
            ),
        )
        console.print("[bold green]"+_("Got that, thanks!")+"[/bold green]")

    if yolo:
        config.setdefault("agent", {})["mode"] = "yolo"
    if cost_limit is not None:
        config.setdefault("agent", {})["cost_limit"] = cost_limit
    if exit_immediately:
        config.setdefault("agent", {})["confirm_exit"] = False
    if model_class is not None:
        config.setdefault("model", {})["model_class"] = model_class
    model = get_model(model_name, config.get("model", {}))
    env = LocalEnvironment(**config.get("env", {}))

    # 视觉标志（visual flag）和 MITA_VISUAL_MODE_DEFAULT 都会切换模式，因此其效果本质上是一个异或（XOR）操作。
    agent_class = InteractiveAgent
    if visual == (os.getenv("MITA_VISUAL_MODE_DEFAULT", "false") == "false"):
        agent_class = TextualAgent

    agent = agent_class(model, env, **config.get("agent", {}))
    exit_status, result, extra_info = None, None, None
    try:
        exit_status, result = agent.run(task)  # type: ignore[arg-type]
    except Exception as e:
        logger.error(_("Error running agent: {error}").format(error=e), exc_info=True)
        exit_status, result = type(e).__name__, str(e)
        extra_info = {"traceback": traceback.format_exc()}
    finally:
        if output:
            save_traj(agent, output, exit_status=exit_status, result=result, extra_info=extra_info)  # type: ignore[arg-type]
    return agent


if __name__ == "__main__":
    app()
