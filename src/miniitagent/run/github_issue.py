#!/usr/bin/env python3
import os
from pathlib import Path

import requests
import typer
import yaml
from rich.console import Console

from miniitagent.agents.interactive import InteractiveAgent
from miniitagent.config import builtin_config_dir, get_config_path
from miniitagent.environments.docker import DockerEnvironment
from miniitagent.models import get_model
from miniitagent.run.extra.config import configure_if_first_time
from miniitagent.run.utils.save import save_traj

DEFAULT_CONFIG = Path(os.getenv("MITA_GITHUB_CONFIG_PATH", builtin_config_dir / "github_issue.yaml"))
console = Console(highlight=False)
app = typer.Typer(rich_markup_mode="rich", add_completion=False)


def fetch_github_issue(issue_url: str) -> str:
    """从 URL 获取 GitHub issue 的文本内容。"""
    # Convert GitHub issue URL to API URL
    api_url = issue_url.replace("github.com", "api.github.com/repos").replace("/issues/", "/issues/")

    headers = {}
    if github_token := os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = f"token {github_token}"

    response = requests.get(api_url, headers=headers)
    issue_data = response.json()

    title = issue_data["title"]
    body = issue_data["body"] or ""

    return f"GitHub Issue: {title}\n\n{body}"


# fmt: off
@app.command()
def main(
    issue_url: str = typer.Option(prompt="请输入 GitHub issue 链接", help="GitHub issue 的 URL"),
    config: Path = typer.Option(DEFAULT_CONFIG, "-c", "--config", help="配置文件路径"),
    model: str | None = typer.Option(None, "-m", "--model", help="要使用的模型"),
    model_class: str | None = typer.Option(
        None, 
        "--model-class", 
        help="要使用的模型类（例如 'anthropic' 或 'minisweagent.models.anthropic.AnthropicModel'）",
        rich_help_panel="高级选项"
    ),
    yolo: bool = typer.Option(False, "-y", "--yolo", help="无需确认直接运行"),
) -> InteractiveAgent:
    # fmt: on
    """在 GitHub issue 上运行 mini-IT-agent"""
    configure_if_first_time()

    config_path = get_config_path(config)
    console.print(f"正在从以下位置加载智能体配置： [bold green]'{config_path}'[/bold green]")
    _config = yaml.safe_load(config_path.read_text())
    _agent_config = _config.setdefault("agent", {})
    if yolo:
        _agent_config["mode"] = "yolo"
    if model_class is not None:
        _config.setdefault("model", {})["model_class"] = model_class

    task = fetch_github_issue(issue_url)

    agent = InteractiveAgent(
        get_model(model, _config.get("model", {})),
        DockerEnvironment(**_config.get("environment", {})),
        **_agent_config,
    )

    repo_url = issue_url.split("/issues/")[0]
    if github_token := os.getenv("GITHUB_TOKEN"):
        repo_url = repo_url.replace("https://github.com/", f"https://{github_token}@github.com/") + ".git"

    agent.env.execute(f"git clone {repo_url} /testbed", cwd="/")

    exit_status, result = None, None
    try:
        exit_status, result = agent.run(task)
    except KeyboardInterrupt:
        console.print("\n[bold red]KeyboardInterrupt -- goodbye[/bold red]")
    finally:
        save_traj(agent, Path("traj.json"), exit_status=exit_status, result=result)
    return agent


if __name__ == "__main__":
    app()
