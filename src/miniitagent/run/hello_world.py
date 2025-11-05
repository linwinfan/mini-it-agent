import os
from pathlib import Path

import typer
import yaml

from miniitagent import package_dir
from miniitagent.agents.default import DefaultAgent
from miniitagent.environments.local import LocalEnvironment
from miniitagent.models.litellm_model import LitellmModel

app = typer.Typer()


@app.command()
def main(
    task: str = typer.Option(
        ..., 
        "-t", "--task", 
        help="任务/问题描述", 
        show_default=False, 
        prompt=True
    ),
    model_name: str = typer.Option(
        os.getenv("MITA_MODEL_NAME"),
        "-m", "--model",
        help="模型名称（默认使用环境变量 MITA_MODEL_NAME 的值）",
        prompt="您想使用哪个模型？"
    ),
) -> DefaultAgent:
    agent = DefaultAgent(
        LitellmModel(model_name=model_name),
        LocalEnvironment(),
        **yaml.safe_load(Path(package_dir / "config" / "default.yaml").read_text())["agent"],
    )
    agent.run(task)
    return agent


if __name__ == "__main__":
    app()
