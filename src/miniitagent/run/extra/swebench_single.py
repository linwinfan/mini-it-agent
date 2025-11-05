"""Run on a single SWE-Bench instance."""

import traceback
from pathlib import Path

import typer
import yaml
from datasets import load_dataset

from miniitagent import global_config_dir
from miniitagent.agents.interactive import InteractiveAgent
from miniitagent.config import builtin_config_dir, get_config_path
from miniitagent.models import get_model
from miniitagent.run.extra.swebench import (
    DATASET_MAPPING,
    get_sb_environment,
)
from miniitagent.run.utils.save import save_traj
from miniitagent.utils.log import logger

app = typer.Typer(add_completion=False)

DEFAULT_OUTPUT = global_config_dir / "last_swebench_single_run.traj.json"


# fmt: off
@app.command()
def main(
    subset: str = typer.Option(
        "lite",
        "--subset",
        help="要使用的 SWE-Bench 子集，或数据集路径",
        rich_help_panel="数据选择"
    ),
    split: str = typer.Option(
        "dev",
        "--split",
        help="数据集划分（如 dev、test 等）",
        rich_help_panel="数据选择"
    ),
    instance_spec: str = typer.Option(
        0,
        "-i", "--instance",
        help="SWE-Bench 实例 ID 或索引",
        rich_help_panel="数据选择"
    ),
    model_name: str | None = typer.Option(
        None,
        "-m", "--model",
        help="要使用的模型",
        rich_help_panel="基础选项"
    ),
    model_class: str | None = typer.Option(
        None,
        "-c", "--model-class",
        help="要使用的模型类（例如 'anthropic' 或 'minisweagent.models.anthropic.AnthropicModel'）",
        rich_help_panel="高级选项"
    ),
    config_path: Path = typer.Option(
        builtin_config_dir / "extra" / "swebench.yaml",
        "-c", "--config",
        help="配置文件路径",
        rich_help_panel="基础选项"
    ),
    environment_class: str | None = typer.Option(
        None,
        "--environment-class",
        rich_help_panel="高级选项"
    ),
    exit_immediately: bool = typer.Option(
        False,
        "--exit-immediately",
        help="当智能体希望结束时立即退出，而不是提示用户确认",
        rich_help_panel="基础选项"
    ),
    output: Path = typer.Option(
        DEFAULT_OUTPUT,
        "-o", "--output",
        help="输出轨迹文件路径",
        rich_help_panel="基础选项"
    ),
) -> None:
    # fmt: on
    """在单个 SWE-Bench 实例上运行。"""
    dataset_path = DATASET_MAPPING.get(subset, subset)
    logger.info(f"正在从 {dataset_path} 加载数据集，划分：{split}...")
    instances = {
        inst["instance_id"]: inst  # type: ignore
        for inst in load_dataset(dataset_path, split=split)
    }
    if instance_spec.isnumeric():
        instance_spec = sorted(instances.keys())[int(instance_spec)]
    instance: dict = instances[instance_spec]  # type: ignore

    config_path = get_config_path(config_path)
    logger.info(f"正在从 '{config_path}' 加载智能体配置")
    config = yaml.safe_load(config_path.read_text())
    if environment_class is not None:
        config.setdefault("environment", {})["environment_class"] = environment_class
    if model_class is not None:
        config.setdefault("model", {})["model_class"] = model_class
    if exit_immediately:
        config.setdefault("agent", {})["confirm_exit"] = False

    env = get_sb_environment(config, instance)
    agent = InteractiveAgent(
        get_model(model_name, config.get("model", {})),
        env,
        **({"mode": "yolo"} | config.get("agent", {})),
    )

    exit_status, result, extra_info = None, None, None
    try:
        exit_status, result = agent.run(instance["problem_statement"])  # type: ignore[arg-type]
    except Exception as e:
        logger.error(f"处理实例 {instance_spec} 时出错：{e}", exc_info=True)
        exit_status, result = type(e).__name__, str(e)
        extra_info = {"traceback": traceback.format_exc()}
    finally:
        save_traj(agent, output, exit_status=exit_status, result=result, extra_info=extra_info)  # type: ignore[arg-type]


if __name__ == "__main__":
    app()
