import dataclasses
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

from miniitagent import Agent, __version__


def _get_class_name_with_module(obj: Any) -> str:
    """获取包含模块路径的完整类名。"""
    return f"{obj.__class__.__module__}.{obj.__class__.__name__}"


def _asdict(obj: Any) -> dict:
    """将配置对象转换为字典。"""
    if dataclasses.is_dataclass(obj):
        return dataclasses.asdict(obj)  # type: ignore[arg-type]
    return obj  # let's try our luck


def save_traj(
    agent: Agent | None,
    path: Path,
    *,
    print_path: bool = True,
    exit_status: str | None = None,
    result: str | None = None,
    extra_info: dict | None = None,
    print_fct: Callable = print,
    **kwargs,
):
    """将智能体的轨迹保存到文件中。

    Args:  
        agent: 要保存其轨迹的智能体。  
        path: 保存轨迹的文件路径。  
        print_path: 是否在终端打印路径确认信息。  
        exit_status: 智能体的退出状态。  
        result: 智能体的结果或提交内容。  
        extra_info: 要保存的额外信息（将被合并到 `info` 字典中）。  
        **kwargs: 其他要保存的信息（将被合并到顶层字典中）。

    """
    data = {
        "info": {
            "exit_status": exit_status,
            "submission": result,
            "model_stats": {
                "instance_cost": 0.0,
                "api_calls": 0,
            },
            "mini_version": __version__,
        },
        "messages": [],
        "trajectory_format": "mini-it-agent-1",
    } | kwargs
    if agent is not None:
        data["info"]["model_stats"]["instance_cost"] = agent.model.cost
        data["info"]["model_stats"]["api_calls"] = agent.model.n_calls
        data["messages"] = agent.messages
        data["info"]["config"] = {
            "agent": _asdict(agent.config),
            "model": _asdict(agent.model.config),
            "environment": _asdict(agent.env.config),
            "agent_type": _get_class_name_with_module(agent),
            "model_type": _get_class_name_with_module(agent.model),
            "environment_type": _get_class_name_with_module(agent.env),
        }
    if extra_info:
        data["info"].update(extra_info)

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2))
    if print_path:
        print_fct(f"智能体运行轨迹已保存至 '{path}'")
