"""
此文件提供：

- 全局配置文件和相对目录的路径设置
- 版本号管理
- mini-it-agent核心组件的协议（Protocols）
  得益于协议和鸭子类型（duck typing）的“魔法”，你基本上可以忽略它们，除非你需要静态类型检查。
"""

__version__ = "0.10.0"

import os
from pathlib import Path
from typing import Any, Protocol

import dotenv
from platformdirs import user_config_dir
from rich.console import Console

from miniitagent.utils.log import logger

package_dir = Path(__file__).resolve().parent

global_config_dir = Path(os.getenv("MITA_GLOBAL_CONFIG_DIR") or user_config_dir("mini-it-agent"))
global_config_dir.mkdir(parents=True, exist_ok=True)
global_config_file = Path(global_config_dir) / ".env"

if not os.getenv("MITA_SILENT_STARTUP"):
    Console().print(
        f"👋 我是 [bold green]网际智能运维助手[/bold green] 版本 [bold green]{__version__}[/bold green].\n"
        f"从 [bold green]'{global_config_file}'[/bold green] 加载全局配置"
    )
dotenv.load_dotenv(dotenv_path=global_config_file)


# === Protocols ===
# You can ignore them unless you want static type checking.


class Model(Protocol):
    """Protocol for language models."""

    config: Any
    cost: float
    n_calls: int

    def query(self, messages: list[dict[str, str]], **kwargs) -> dict: ...

    def get_template_vars(self) -> dict[str, Any]: ...


class Environment(Protocol):
    """Protocol for execution environments."""

    config: Any

    def execute(self, command: str, cwd: str = "") -> dict[str, str]: ...

    def get_template_vars(self) -> dict[str, Any]: ...


class Agent(Protocol):
    """Protocol for agents."""

    model: Model
    env: Environment
    messages: list[dict[str, str]]
    config: Any

    def run(self, task: str, **kwargs) -> tuple[str, str]: ...


__all__ = [
    "Agent",
    "Model",
    "Environment",
    "package_dir",
    "__version__",
    "global_config_file",
    "global_config_dir",
    "logger",
]
