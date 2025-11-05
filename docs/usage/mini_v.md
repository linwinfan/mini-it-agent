# `mini -v`

!!! abstract "概述"

```
* `mini -v` 是一个基于分页器（pager-style）的交互式命令行界面，用于在本地环境中使用 mini-IT-agent（适用于不需要沙箱隔离或大规模批处理的工作流）。
* 与 [`mini`](mini.md) 相比，`mini -v` 提供了基于 [Textual](https://textual.textualize.io/) 的更高级用户界面。
```

## 命令行选项

调用方式：

```bash
mini -v [其他选项]
```

!!! tip "默认启用可视化模式"

```
如果你想默认使用可视化模式，可将环境变量 `MITA_VISUAL_MODE_DEFAULT` 设为 `true`：
（例如：`mini-extra config set MITA_VISUAL_MODE_DEFAULT true`）
```

常用参数：

- `-h` / `--help`：显示帮助信息
- `-t` / `--task`：指定要运行的任务（否则会提示输入）
- `-c` / `--config`：指定配置文件；若未指定，则使用默认的 [`mini.yaml`] 或由环境变量 `MITA_MINI_CONFIG_PATH` 指定的文件（详见 [全局配置](../advanced/global_configuration.md)）。
  只需提供配置文件名即可，例如 `-c mini.yaml`（解析逻辑见 [全局配置](../advanced/global_configuration.md)）。
- `-m` / `--model`：指定使用的模型；若未指定，则使用环境变量 `MITA_MODEL_NAME` 中定义的模型（详见 [全局配置](../advanced/global_configuration.md)）。
- `-y` / `--yolo`：以 `yolo` 模式启动（见下文）

## 快捷键

!!! tip "聚焦输入框"

```
当你需要输入文本时，输入框会自动获得焦点。
你可以按 `Tab` 或 `Esc` 在输入框控件和下方的全局控件之间切换。
```

- `F1` 或 `?`：显示快捷键帮助
- `q`（或 `Ctrl+Q`）：退出代理
- `c`：切换到 `confirm`（确认）模式
- `y`（或 `Ctrl+Y`）：切换到 `yolo`（自由执行）模式
- `h` 或 `←`（左箭头）：回到代理的上一步
- `l` 或 `→`（右箭头）：前进到代理的下一步
- `0`：跳转到第一步
- `$`：跳转到最后一步
- `j` 或 `↓`（下箭头）：向下滚动
- `k` 或 `↑`（上箭头）：向上滚动

## 运行模式

`mini -v` 提供以下三种操作模式：

- **`confirm`（确认模式，快捷键：`c`）**：
  大语言模型（LM）提出一个动作，用户需按 Enter 确认执行，或输入拒绝理由取消。
- **`yolo`（自由模式，快捷键：`y`）**：
  LM 提出的动作将**立即执行，无需确认**。
- **`human`（人工接管模式，快捷键：`u`）**：
  用户被提示直接输入并执行命令。

你可以在任何时候按下 `c`、`y` 或 `u` 键在模式之间切换。

`mini -v` 默认以 `confirm` 模式启动。若想直接进入 `yolo` 模式，可在命令行添加 `-y` 或 `--yolo` 参数。

### 常见问题（FAQ）

> 如何在屏幕上选择/复制文本？

按住 `Alt`（macOS 上为 `Option`）键，然后用鼠标选择文本即可。

## 其他提示

- `mini` 会将你**上一次运行的完整历史记录**保存到全局配置目录中。
  启动 `mini` 时会打印该目录的路径。

## 实现细节

??? note "默认配置"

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

