#!/usr/bin/env python3

"""以批量模式在 SWE-bench 实例上运行 mini-IT-agent。

我们提供了两个脚本来在 SWE-bench 基准上运行：

- `mini-extra swebench` 以批量模式运行所有任务实例。  
- `mini-extra swebench-single` 以交互方式运行单个任务实例（适用于调试）。

你也可以查看这些运行脚本，了解如何构建自己的批量处理流水线。

**用法**

### Docker 容器可用性

Linux 的 Docker 容器假设使用的是 x86 架构；在其他架构（如 ARM）上可能无法正常运行。

---

### 快速开始

我们提供了两个不同的脚本：`swebench` 和 `swebench-single`：

- **批量模式（Batch mode）**：并行运行所有任务实例  
- **单实例模式（Single instance）**：用于调试

```bash
mini-extra swebench --help
# 或
python src/minisweagent/run/extra/swebench.py --help

# 示例：
mini-extra swebench \
    --model anthropic/claude-sonnet-4-5-20250929 \
    --subset verified \
    --split test \
    --workers 4
```

#### 基础参数（Basic flags）：
- `-o, --output`：输出目录  
- `-m, --model`：使用的模型  
- `-c, --config`：配置文件路径（默认为 config 目录下的 `swebench.yaml`）  
- `-w, --workers`：并行处理的工作线程数（默认：1）

#### 数据选择参数（Data selection flags）：
- `--subset`：要使用的 SWE-bench 子集或自定义数据集路径（默认：`lite`）  
- `--split`：数据集划分（默认：`dev`）  
- `--slice`：切片指定（例如 `'0:5'` 表示前 5 个实例）  
- `--filter`：通过正则表达式过滤实例 ID  
- `--shuffle`：是否打乱实例顺序（默认：否）  
- `--redo-existing`：是否重新运行已存在的实例（默认：否）

#### 高级参数（Advanced flags）：
- `--environment-class`：要使用的环境类型（推荐：`docker` 或 `singularity`）

---

### 在 SWE-bench 上评估

你有两种评估方式可选：

- **基于云的免费评估（Cloud-based evaluation）**  
- **本地评估（Local evaluation）**

你可以使用 `sb-cli` 进行极快的**免费云评估**。安装后获取 token，然后运行：

```bash
sb-cli submit swe-bench_verified test --predictions_path preds.json --run_id some-id-for-your-run
```

通常 20 分钟内即可获得结果（耗时不取决于实例数量，而取决于 SWE-bench 中最慢的那个实例）。

---

### 常见问题（FAQ）

**Q：我可以设置全局费用限制吗？**  
A：可以。通过环境变量或全局配置中的 `MITA_GLOBAL_CALL_LIMIT` 和 `MITA_GLOBAL_COST_LIMIT` 设置。详见“全局配置”文档。

**Q：我用 `KeyboardInterrupt`（Ctrl+C）中止后，未完成的任务会怎样？**  
A：轨迹仅在任务完成后保存，因此下次直接重新运行脚本通常即可继续。但请检查 `preds.json` 中是否包含因中止而残留的记录。

**Q：我已删除轨迹文件，但某些任务仍卡住？**  
A：已完成实例是根据 `preds.json` 推断的。请从该文件中手动删除对应条目。

**Q：如何在其他数据集上运行？**  
A：只要数据集符合 SWE-bench 格式，就可以通过 `--subset /path/to/your/dataset` 指定自定义数据集。该数据集需能通过 `datasets.load_dataset(path, split=split)` 加载。

**Q：某些任务长时间卡在 “initializing task” 或超时？**  
A：可能正在拉取 Docker 镜像。下次运行会立刻开始。若因 `docker pull` 超时，可将配置中的 `environment.pull_timeout` 从默认的 120 秒调高。

**Q：我遇到 Docker 问题怎么办？**  
A：尝试手动运行控制台中打印出的 `docker` 命令排查问题。用 `docker ps` 确认容器是否运行，并通过 `docker exec -it <容器ID> ls` 测试交互。

**Q：我的 HPC 集群不支持 Docker？**  
A：可在智能体配置文件中设置 `environment.environment_class: singularity`，或命令行添加 `--environment-class singularity`，使用 Singularity/Apptainer 后端。

**Q：能否在环境中运行启动命令？**  
A：可以。使用 `run.env_startup_command` 配置项。例如：

```yaml
run:
  env_startup_command: "apt-get update && apt-get install -y python3-pip"
```

该命令会通过 Jinja2 模板渲染，支持使用实例变量。例如：

```yaml
run:
  env_startup_command: "git clone {{ repo_url }} . --force"
```

这在使用 bubblewrap 等轻量环境时特别有用。

**Q：SWE-bench 支持哪些运行环境？**  
A：目前支持 `docker`、`singularity`（或 `apptainer`）和 `bubblewrap`。可通过 `environment_class` 配置指定。

"""


import concurrent.futures
import json
import random
import re
import threading
import time
import traceback
from pathlib import Path

import typer
import yaml
from datasets import load_dataset
from jinja2 import StrictUndefined, Template
from rich.live import Live

from miniitagent import Environment
from miniitagent.agents.default import DefaultAgent
from miniitagent.config import builtin_config_dir, get_config_path
from miniitagent.environments import get_environment
from miniitagent.models import get_model
from miniitagent.run.extra.utils.batch_progress import RunBatchProgressManager
from miniitagent.run.utils.save import save_traj
from miniitagent.utils.log import add_file_handler, logger

_HELP_TEXT = """Run mini-SWE-agent on SWEBench instances.

[not dim]
More information about the usage: [bold green]https://mini-swe-agent.com/latest/usage/swebench/[/bold green]
[/not dim]
"""

app = typer.Typer(rich_markup_mode="rich", add_completion=False)

DATASET_MAPPING = {
    "full": "princeton-nlp/SWE-Bench",
    "verified": "princeton-nlp/SWE-Bench_Verified",
    "lite": "princeton-nlp/SWE-Bench_Lite",
    "multimodal": "princeton-nlp/SWE-Bench_Multimodal",
    "multilingual": "swe-bench/SWE-Bench_Multilingual",
    "smith": "SWE-bench/SWE-smith",
    "_test": "klieret/swe-bench-dummy-test-dataset",
}


_OUTPUT_FILE_LOCK = threading.Lock()


class ProgressTrackingAgent(DefaultAgent):
    """Simple wrapper around DefaultAgent that provides progress updates."""

    def __init__(self, *args, progress_manager: RunBatchProgressManager, instance_id: str = "", **kwargs):
        super().__init__(*args, **kwargs)
        self.progress_manager: RunBatchProgressManager = progress_manager
        self.instance_id = instance_id

    def step(self) -> dict:
        """Override step to provide progress updates."""
        self.progress_manager.update_instance_status(
            self.instance_id, f"Step {self.model.n_calls + 1:3d} (${self.model.cost:.2f})"
        )
        return super().step()


def get_swebench_docker_image_name(instance: dict) -> str:
    """Get the image name for a SWEBench instance."""
    image_name = instance.get("image_name", None)
    if image_name is None:
        # Docker doesn't allow double underscore, so we replace them with a magic token
        iid = instance["instance_id"]
        id_docker_compatible = iid.replace("__", "_1776_")
        image_name = f"docker.io/swebench/sweb.eval.x86_64.{id_docker_compatible}:latest".lower()
    return image_name


def get_sb_environment(config: dict, instance: dict) -> Environment:
    env_config = config.setdefault("environment", {})
    env_config["environment_class"] = env_config.get("environment_class", "docker")
    image_name = get_swebench_docker_image_name(instance)
    if env_config["environment_class"] == "docker":
        env_config["image"] = image_name
    elif env_config["environment_class"] == "singularity":
        env_config["image"] = "docker://" + image_name
    env = get_environment(env_config)
    if startup_command := config.get("run", {}).get("env_startup_command"):
        startup_command = Template(startup_command, undefined=StrictUndefined).render(**instance)
        out = env.execute(startup_command)
        if out["returncode"] != 0:
            raise RuntimeError(f"Error executing startup command: {out}")
    return env


def update_preds_file(output_path: Path, instance_id: str, model_name: str, result: str):
    """Update the output JSON file with results from a single instance."""
    with _OUTPUT_FILE_LOCK:
        output_data = {}
        if output_path.exists():
            output_data = json.loads(output_path.read_text())
        output_data[instance_id] = {
            "model_name_or_path": model_name,
            "instance_id": instance_id,
            "model_patch": result,
        }
        output_path.write_text(json.dumps(output_data, indent=2))


def remove_from_preds_file(output_path: Path, instance_id: str):
    """Remove an instance from the predictions file."""
    if not output_path.exists():
        return
    with _OUTPUT_FILE_LOCK:
        output_data = json.loads(output_path.read_text())
        if instance_id in output_data:
            del output_data[instance_id]
            output_path.write_text(json.dumps(output_data, indent=2))


def process_instance(
    instance: dict,
    output_dir: Path,
    config: dict,
    progress_manager: RunBatchProgressManager,
) -> None:
    """Process a single SWEBench instance."""
    instance_id = instance["instance_id"]
    instance_dir = output_dir / instance_id
    # avoid inconsistent state if something here fails and there's leftover previous files
    remove_from_preds_file(output_dir / "preds.json", instance_id)
    (instance_dir / f"{instance_id}.traj.json").unlink(missing_ok=True)
    model = get_model(config=config.get("model", {}))
    task = instance["problem_statement"]

    progress_manager.on_instance_start(instance_id)
    progress_manager.update_instance_status(instance_id, "Pulling/starting docker")

    agent = None
    extra_info = None

    try:
        env = get_sb_environment(config, instance)
        agent = ProgressTrackingAgent(
            model,
            env,
            progress_manager=progress_manager,
            instance_id=instance_id,
            **config.get("agent", {}),
        )
        exit_status, result = agent.run(task)
    except Exception as e:
        logger.error(f"Error processing instance {instance_id}: {e}", exc_info=True)
        exit_status, result = type(e).__name__, str(e)
        extra_info = {"traceback": traceback.format_exc()}
    finally:
        save_traj(
            agent,
            instance_dir / f"{instance_id}.traj.json",
            exit_status=exit_status,
            result=result,
            extra_info=extra_info,
            instance_id=instance_id,
            print_fct=logger.info,
        )
        update_preds_file(output_dir / "preds.json", instance_id, model.config.model_name, result)
        progress_manager.on_instance_end(instance_id, exit_status)


def filter_instances(
    instances: list[dict], *, filter_spec: str, slice_spec: str = "", shuffle: bool = False
) -> list[dict]:
    """Filter and slice a list of SWEBench instances."""
    if shuffle:
        instances = sorted(instances.copy(), key=lambda x: x["instance_id"])
        random.seed(42)
        random.shuffle(instances)
    before_filter = len(instances)
    instances = [instance for instance in instances if re.match(filter_spec, instance["instance_id"])]
    if (after_filter := len(instances)) != before_filter:
        logger.info(f"Instance filter: {before_filter} -> {after_filter} instances")
    if slice_spec:
        values = [int(x) if x else None for x in slice_spec.split(":")]
        instances = instances[slice(*values)]
        if (after_slice := len(instances)) != before_filter:
            logger.info(f"Instance slice: {before_filter} -> {after_slice} instances")
    return instances


# fmt: off
@app.command(help=_HELP_TEXT)
def main(
    subset: str = typer.Option("lite", "--subset", help="SWEBench subset to use or path to a dataset", rich_help_panel="Data selection"),
    split: str = typer.Option("dev", "--split", help="Dataset split", rich_help_panel="Data selection"),
    slice_spec: str = typer.Option("", "--slice", help="Slice specification (e.g., '0:5' for first 5 instances)", rich_help_panel="Data selection"),
    filter_spec: str = typer.Option("", "--filter", help="Filter instance IDs by regex", rich_help_panel="Data selection"),
    shuffle: bool = typer.Option(False, "--shuffle", help="Shuffle instances", rich_help_panel="Data selection"),
    output: str = typer.Option("", "-o", "--output", help="Output directory", rich_help_panel="Basic"),
    workers: int = typer.Option(1, "-w", "--workers", help="Number of worker threads for parallel processing", rich_help_panel="Basic"),
    model: str | None = typer.Option(None, "-m", "--model", help="Model to use", rich_help_panel="Basic"),
    model_class: str | None = typer.Option(None, "-c", "--model-class", help="Model class to use (e.g., 'anthropic' or 'minisweagent.models.anthropic.AnthropicModel')", rich_help_panel="Advanced"),
    redo_existing: bool = typer.Option(False, "--redo-existing", help="Redo existing instances", rich_help_panel="Data selection"),
    config_spec: Path = typer.Option( builtin_config_dir / "extra" / "swebench.yaml", "-c", "--config", help="Path to a config file", rich_help_panel="Basic"),
    environment_class: str | None = typer.Option( None, "--environment-class", help="Environment type to use. Recommended are docker or singularity", rich_help_panel="Advanced"),
) -> None:
    # fmt: on
    output_path = Path(output)
    output_path.mkdir(parents=True, exist_ok=True)
    logger.info(f"Results will be saved to {output_path}")
    add_file_handler(output_path / "minisweagent.log")

    dataset_path = DATASET_MAPPING.get(subset, subset)
    logger.info(f"Loading dataset {dataset_path}, split {split}...")
    instances = list(load_dataset(dataset_path, split=split))

    instances = filter_instances(instances, filter_spec=filter_spec, slice_spec=slice_spec, shuffle=shuffle)
    if not redo_existing and (output_path / "preds.json").exists():
        existing_instances = list(json.loads((output_path / "preds.json").read_text()).keys())
        logger.info(f"Skipping {len(existing_instances)} existing instances")
        instances = [instance for instance in instances if instance["instance_id"] not in existing_instances]
    logger.info(f"Running on {len(instances)} instances...")

    config_path = get_config_path(config_spec)
    logger.info(f"Loading agent config from '{config_path}'")
    config = yaml.safe_load(config_path.read_text())
    if environment_class is not None:
        config.setdefault("environment", {})["environment_class"] = environment_class
    if model is not None:
        config.setdefault("model", {})["model_name"] = model
    if model_class is not None:
        config.setdefault("model", {})["model_class"] = model_class

    progress_manager = RunBatchProgressManager(len(instances), output_path / f"exit_statuses_{time.time()}.yaml")

    def process_futures(futures: dict[concurrent.futures.Future, str]):
        for future in concurrent.futures.as_completed(futures):
            try:
                future.result()
            except concurrent.futures.CancelledError:
                pass
            except Exception as e:
                instance_id = futures[future]
                logger.error(f"Error in future for instance {instance_id}: {e}", exc_info=True)
                progress_manager.on_uncaught_exception(instance_id, e)

    with Live(progress_manager.render_group, refresh_per_second=4):
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
            futures = {
                executor.submit(process_instance, instance, output_path, config, progress_manager): instance[
                    "instance_id"
                ]
                for instance in instances
            }
            try:
                process_futures(futures)
            except KeyboardInterrupt:
                logger.info("Cancelling all pending jobs. Press ^C again to exit immediately.")
                for future in futures:
                    if not future.running() and not future.done():
                        future.cancel()
                process_futures(futures)


if __name__ == "__main__":
    app()
