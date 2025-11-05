# `mini`

!!! abstract "概述"

```
* `mini` 是一个 REPL 风格的交互式命令行界面，用于在本地环境中使用 mini-IT-agent（适用于不需要沙箱隔离或大规模批处理的工作流）。
* 与 [`mini -v`](mini_v.md) 相比，`mini` 更轻量，且无需多线程支持。
```

## 命令行选项

常用参数：

- `-h` / `--help`：显示帮助信息
- `-t` / `--task`：指定要运行的任务（否则会提示输入）
- `-c` / `--config`：指定配置文件；若未指定，则使用默认的 [`mini.yaml`]或由环境变量 `MITA_MINI_CONFIG_PATH` 指定的文件（详见 [全局配置](../advanced/global_configuration.md)）。
  只需提供配置文件名即可，例如 `-c mini.yaml`（解析逻辑见 [全局配置](../advanced/global_configuration.md)）。
- `-m` / `--model`：指定使用的模型；若未指定，则使用环境变量 `MITA_MODEL_NAME` 中定义的模型（详见 [全局配置](../advanced/global_configuration.md)）。
- `-y` / `--yolo`：以 `yolo` 模式启动（见下文）

## 运行模式

`mini` 提供三种操作模式：

- **`confirm`（确认模式，命令：`/c`）**：
  大语言模型（LM）提出一个动作，用户需按 Enter 确认执行，或输入拒绝理由取消。
- **`yolo`（自由模式，命令：`/y`）**：
  LM 提出的动作将**立即执行，无需确认**。
- **`human`（人工接管模式，命令：`/u`）**：
  用户完全接管，可手动输入并执行任意命令。

你可以在智能体等待输入的任何时候，通过输入 `/c`、`/y` 或 `/u` 在模式间切换。
此外，随时按 `Ctrl+C` 可中断代理运行，之后也可自由切换模式。

`mini` 默认以 `confirm` 模式启动。若想直接进入 `yolo` 模式，可在命令行添加 `-y` 或 `--yolo` 参数。

## 其他提示

- `mini` 会将你**上一次运行的完整历史记录**保存到全局配置目录中。
  启动 `mini` 时会打印该目录的路径。

## 实现细节

??? note "默认配置"

```
- [在 GitHub 上查看](https://github.com/swe-agent/mini-swe-agent/blob/main/src/minisweagent/config/mini.yaml)

```yaml
--8<-- "src/minisweagent/config/mini.yaml"
```

```
??? note "运行脚本"
```

- [API 参考](../reference/run/mini.md)

```python
--8<-- "src/minisweagent/run/mini.py"
```

```
??? note "代理类"
```

- [API 参考](../reference/agents/interactive.md)

```python
--8<-- "src/minisweagent/agents/interactive.py"
```

```
{% include-markdown "../_footer.md" %}
```


