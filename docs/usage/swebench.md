# SWE-bench

!!! abstract "概述"

```
* 我们提供了两个脚本用于在 [SWE-bench](https://www.swebench.com/) 基准上运行。
* `mini-extra swebench` 以批处理模式运行所有任务实例。
* `mini-extra swebench-single` 针对单个任务实例运行，并支持交互（适用于调试）。
* 你也可以查看这些运行脚本，了解如何构建自己的批处理流水线。
```

<figure markdown="span">
  <div class="gif-container gif-container-styled" data-glightbox-disabled>
    <img src="https://github.com/SWE-agent/swe-agent-media/blob/main/media/mini/png/swebench.png?raw=true"
         data-gif="https://github.com/SWE-agent/swe-agent-media/blob/main/media/mini/gif/swebench.gif?raw=true"
         alt="swebench" data-glightbox="false" width="600" />
  </div>
</figure>

## 使用方法

!!! warning "Docker 容器可用性"

```
Linux 的 Docker 容器默认基于 x86 架构；
在其他架构（如 ARM）上可能无法运行。
```

!!! tip "快速入门"

```
我们提供了两个不同的脚本：`swebench` 和 `swebench-single`：

=== "批处理模式"

    批处理模式并行运行所有任务实例。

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

    基础参数：

    - `-o`, `--output` - 输出目录
    - `-m`, `--model` - 使用的模型
    - `-c`, `--config` - 配置文件路径（默认：`config` 目录下的 `swebench.yaml`）
    - `-w`, `--workers` - 并行处理的工作线程数（默认：`1`）

    数据选择参数：

    - `--subset` - 要使用的 SWE-bench 子集或数据集路径（默认：`lite`）
    - `--split` - 数据集划分（默认：`dev`）
    - `--slice` - 切片指定（例如 `'0:5'` 表示前 5 个实例）
    - `--filter` - 通过正则表达式过滤实例 ID
    - `--shuffle` - 是否打乱实例顺序（默认：`False`）
    - `--redo-existing` - 是否重新运行已存在的实例（默认：`False`）

    高级参数：

    - `--environment-class` - 使用的环境类型（推荐：`docker` 或 `singularity`）

=== "单实例模式（用于调试）"

    单实例模式在单个任务上运行，并支持交互（适合调试）。

    ```bash
    mini-extra swebench-single --help
    # 或
    python src/minisweagent/run/extra/swebench_single.py --help
    # 示例：
    mini-extra swebench-single \
        --subset verified \
        --split test \
        --model anthropic/claude-sonnet-4-5-20250929 \
        -i sympy__sympy-15599
    # 或
    mini-extra swebench-single \
        --subset verified \
        --split test \
        -m anthropic/claude-sonnet-4-5-20250929 \
        -i 0  # 实例索引
    ```

    注意：若希望代理完成任务后立即退出（不提示确认），
    请添加 `--exit-immediately` 参数。

    基础参数：

    - `-m`, `--model` - 使用的模型
    - `-c`, `--config` - 配置文件路径（默认：`config` 目录下的 `swebench.yaml`）
    - `-o`, `--output` - 轨迹输出文件（默认：保存到全局配置目录）

    数据选择参数：

    - `--subset` - 要使用的 SWE-bench 子集或数据集路径（默认：`lite`）
    - `--split` - 数据集划分（默认：`dev`）
    - `-i`, `--instance` - SWE-bench 实例 ID（默认：`0`）

    高级参数：

    - `--environment-class` - 使用的环境类型（推荐：`docker` 或 `singularity`）
    - `--exit-immediately` - 代理完成任务后是否立即退出（默认：`False`）
```

!!! tip "在 SWE-bench 上评估结果"

```
你有两种方式在 SWE-bench 上进行评估：使用我们免费的云评估服务，或本地 SWE-bench CLI。

=== "云评估（推荐）"

    你可以使用 [sb-cli](https://www.swebench.com/sb-cli/) 进行极速、免费的云评估。
    安装并获取 token 后，运行：

    ```bash
    sb-cli submit swe-bench_verified test --predictions_path preds.json --run_id some-id-for-your-run
    ```

    通常 20 分钟内即可获得结果（速度不取决于你运行了多少实例，
    而取决于 SWE-bench 中最耗时的那个实例）。

=== "本地评估"

    你也可以使用本地安装的 [SWE-bench](https://github.com/SWE-bench/SWE-bench) 进行评估：

    ```bash
    python -m swebench.harness.run_evaluation \
        --dataset_name princeton-nlp/SWE-bench_Verified \
        --predictions_path all_preds.jsonl \
        --max_workers <num_workers> \
        --run_id <run_id>
    ```
```

## 常见问题（FAQ）

> 我可以设置全局费用或调用次数限制吗？

可以。通过设置环境变量或全局配置项 `MITA_GLOBAL_CALL_LIMIT` 和 `MITA_GLOBAL_COST_LIMIT` 即可。
详见 [全局配置](../advanced/global_configuration.md)。

> 我用 `KeyboardInterrupt` 中断运行后，未完成的任务会怎样？

轨迹仅在任务完成后保存，因此下次重新运行脚本通常可以继续完成剩余任务。
但请检查 `preds.json` 中是否包含因中断而部分保存的条目。

> 我删除了轨迹文件，但某些任务仍然被跳过。

已完成实例的判断依据是 `preds.json` 文件。请从该文件中手动移除对应条目。

> 如何在自定义数据集上运行？

只要数据格式符合 SWE-bench 规范，即可通过 `--subset /path/to/your/dataset` 指定路径。
该数据集需能通过 `datasets.load_dataset(path, split=split)` 加载。

> 某些任务长时间卡在 “initializing task” 或超时

可能是正在拉取 Docker 镜像——下次运行会立即开始。
如频繁因 `docker pull` 超时，可将环境配置中的 `environment.pull_timeout` 从默认的 `120` 秒调高。

> 我遇到 Docker 问题怎么办？

尝试手动运行控制台打印出的 Docker 命令以排查问题。
用 `docker ps` 确认容器是否运行，并用 `docker exec -it <容器ID> ls` 验证是否可交互。

> 我的 HPC 集群不支持 Docker。

你可以在 [代理配置文件](../advanced/yaml_configuration.md) 中将 `environment.environment_class` 设为 `singularity`，
或在命令行指定 `--environment-class singularity`。

> 能否在环境启动时运行自定义命令？

可以。使用 `run.env_startup_command` 配置项即可。例如：

```yaml
run:
  env_startup_command: "apt-get update && apt-get install -y python3-pip"
```

该命令通过 `jinja2` 模板渲染，可使用实例变量，例如：

```yaml
run:
  env_startup_command: "git clone {{ repo_url }} . --force"
```

在使用 [`bubblewrap`](../reference/environments/bubblewrap.md) 等轻量环境时尤其有用。

> SWE-bench 支持哪些执行环境？

详见 [环境使用指南](../advanced/environments.md)。

## 实现细节

??? note "默认配置"

```
- [在 GitHub 上查看](https://github.com/swe-agent/mini-swe-agent/blob/main/src/minisweagent/config/extra/swebench.yaml)

```yaml
--8<-- "src/minisweagent/config/extra/swebench.yaml"
```

```
??? note "`swebench.py` 运行脚本"
```

- [在 GitHub 上查看](https://github.com/swe-agent/mini-swe-agent/blob/main/src/minisweagent/run/extra/swebench.py)
- [API 参考](../reference/run/swebench.md)

```python
--8<-- "src/minisweagent/run/extra/swebench.py"
```

```
??? note "`swebench_single.py` 运行脚本"
```

- [在 GitHub 上查看](https://github.com/swe-agent/mini-swe-agent/blob/main/src/minisweagent/run/extra/swebench_single.py)
- [API 参考](../reference/run/swebench_single.md)

```python
--8<-- "src/minisweagent/run/extra/swebench_single.py"
```

```
{% include-markdown "../_footer.md" %}
```

