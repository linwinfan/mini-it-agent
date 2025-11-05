# 常见问题（FAQ）

## 通用问题

!!! question "mini-IT-agent 能在我的系统上运行吗？"

```
mini-IT-agent 应该可以在任何具备 bash shell 的系统上运行，或者通过容器运行时（如 Docker、Singularity、Apptainer 等）模拟 bash 环境的系统上运行。
```

??? question "我该用 mini-IT-agent 还是 it-agent？"

```
如果你符合以下任一情况，应使用 `mini-it-agent`：

- 你想要一个能在本地快速使用的命令行工具；
- 你希望智能体拥有极其简单的控制流；
- 你希望获得更快、更简单且更稳定的沙箱环境和基准评估；
- 你正在进行微调（FT）或强化学习（RL），不想过度拟合到某个特定的智能体框架。

如果你符合以下任一情况，应使用 `it-agent`：

- 你需要特定工具，或想尝试不同工具；
- 你想实验不同的历史记录处理器；
- 你希望在不修改代码的情况下，通过功能强大的 YAML 配置实现高度自定义。

两者共同提供的能力包括：

- 在 SWE-Bench 上的出色表现；
- 轨迹浏览器（trajectory browser）。
```

??? question "`mini` 为什么比 `it-agent` 更简单？"

```
`mini` 比 `swe-agent` 更简单，因为它：

- 除了 bash 之外没有任何工具——甚至不使用大语言模型的工具调用（tool-calling）接口。
  这意味着你无需在运行环境中安装任何额外依赖，只要有 `bash` 即可。
- 历史记录完全是线性的——智能体每一步仅将消息追加到消息列表中，仅此而已。
- 使用 `subprocess.run` 执行动作——每个动作彼此完全独立（而不是维持一个有状态的 shell 会话）。
  这能避免大量问题，相信我。
```

??? question "mini-IT-agent 有哪些局限性？"

```
mini-IT-agent 在各方面都易于扩展，以下假设使用的是默认配置。
正如其在 SWE-bench 上的高分所示，以下这些“局限性”在实践中实际上并不构成问题。

- 除了 bash 外没有其他工具；
- 动作是从三重反引号（```）代码块中解析出来的（而不是依赖函数调用或工具调用格式）；
- 默认使用 `subprocess.run` 执行动作，即每个动作彼此独立（这意味着智能体无法更改目录或导出环境变量；不过环境变量可以按动作单独设置）。
  这种设计能避免大量潜在问题，相信我。

如果你希望在这些方面获得更大灵活性，可以改用 [IT-agent]。
```

??? question "全局配置存储在哪里？"

```
全局配置存储在配置目录下的 `.env` 文件中。
运行 `mini --help` 时会打印出该目录的位置。

`.env` 是一个简单的键值对文件，由 `dotenv` 库读取。
```

## 模型相关

!!! question "你们支持哪些模型？"

```
目前，mini-SWE-agent 支持 [litellm](https://github.com/BerriAI/litellm) 或 [OpenRouter](https://openrouter.ai/) 所支持的所有模型。
如果 litellm 尚未支持某个模型，我们也欢迎通过扩展 `models/` 目录来增加支持。
```

!!! question "如何为模型设置 API 密钥？"

```
API 密钥可以以环境变量方式设置（注意：除非你在 `~/.bashrc` 等文件中设置，否则环境变量不会持久保存），
也可以作为永久密钥写入配置文件。

临时设置（仅当前终端会话有效）：
```bash
export OPENAI_API_KEY=sk-test123
```

永久设置（写入配置文件）：

```bash
mini-extra config set OPENAI_API_KEY sk-test123
```

你也可以直接编辑配置目录中的 `.env` 文件（运行 `mini --help` 可查看其路径）。

```
!!! question "如何设置默认模型？"
```

默认模型通过配置/环境变量 `MITA_MODEL_NAME` 指定。
要永久更改它，可运行：

```bash
mini-extra config set MITA_MODEL_NAME openai/Qwen3-Coder
```

或者直接编辑配置目录中的 `.env` 文件（运行 `mini --help` 可查看其路径）。

```
## 细节问题

??? question "为什么“不需要维持 shell 会话”如此重要？"
<a name="why-no-shell-session"></a>
```

目前大多数智能体都维持一个长期运行的 shell 会话，智能体发出的每个命令都在该会话中执行。
但这远非易事：

1. 很难判断一个命令何时真正结束。本质上你只是把输入“粘贴”进 shell 并回车——但你何时停止读取输出？
   我们尝试过多种启发式方法（如监控进程 PID、等待 shell 回到提示符等），但都不可靠。
   而 `mini` 完全不需要这些！
2. 模型发出的某些危险命令可能直接杀死 shell 会话，之后怎么办？
3. 中断一个正在运行的命令可能会破坏 shell 本身，进而干扰后续所有输出的提取。

`mini` 的做法完全不同：**没有长期运行的 shell 会话**。每个动作都作为独立子进程执行（本质上就是一次 `subprocess.run`、`os.system` 或 `docker exec` 调用）。

这意味着智能体甚至无法切换目录或导出环境变量。
但其实你根本不需要！你可以简单地在每个命令前加上 `cd /path/to/project` 或 `export FOO=bar`（事实上，像 Claude 这样的模型即使你不提醒，也会主动这么做）。

```
{% include-markdown "_footer.md" %}
```

