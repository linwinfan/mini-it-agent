# 仅 100 行代码的 AI 智能体，即可解决大部分IT运维任务

`mini` 适合以下人群：

- **研究人员**：希望在**[基准评测](https://swe-bench.com)**、**[微调](https://swesmith.com/)** 或强化学习（RL）中避免复杂假设、臃肿设计和意外行为
- **开发者**：喜欢像脚本一样**简短、犀利、易读**的工具
- **工程师**：需要一个**极易沙箱化且可随处部署**的系统

以下是其核心特点：

- **极致精简**：核心智能体仅 [100 行 Python 代码](/agents/default.py)（加上 [环境](/environments/local.py)、[模型](/models/litellm_model.py) 和 [脚本](/run/hello_world.py)，总计约 200 行）——无任何花哨依赖！
- **性能强大**：运行极快。
- **便捷易用**：内置 UI，可作为日常运维与开发的瑞士军刀！
- **部署灵活**：除本地环境外，还支持 **Docker**、**Podman**、**Singularity**、**Apptainer** 等多种运行时
- **测试充分**：经充分测试上线
- **前沿技术**：借鉴先进技术开发而成
  
  mini-IT-agent 具有以下优势：
- **除 Bash 外无任何工具** —— 甚至不使用大模型的工具调用（tool-calling）接口。
  这意味着它几乎可与**任何模型**兼容。在沙箱环境中运行时，也无需安装任何额外包——仅需 Bash 即可。
- **完全线性的历史记录** —— 智能体每一步仅将消息追加到对话历史中。
  因此，轨迹（trajectory）与传递给大模型的消息完全一致，**极利于调试和微调**。
- **通过 `subprocess.run` 执行动作** —— 每个动作完全独立（而非维持一个有状态的 Shell 会话）。
  这使得在沙箱中执行变得极其简单（只需将 `subprocess.run` 替换为 `docker exec`），并能轻松横向扩展。
  这一点真的[非常重要]，请相信我们。

正因如此，它成为理想的**基线系统**，让我们能将注意力聚焦于**语言模型本身**（而非智能体框架）。

有些智能体是过度拟合的研究产物，有些则是 UI 臃肿的前端怪物。

`mini` 旨在成为一个**可轻松修改的工具**，而非黑盒。

- **足够简洁**：一眼就能理解
- **足够便捷**：可融入日常运维开发流程
- **足够灵活**：易于扩展

与其它智能体相比，它**极度简化**，原因在于：

- **除 Bash 外无任何工具** —— 不依赖大模型的工具调用接口。
  无需为智能体可能执行的每个具体操作（如创建 PR）实现自定义工具，而是**完全依靠大模型自主利用 Shell 能力**。
  想让它执行特定任务？只需告诉大模型自行解决，无需在智能体中实现。
- **通过 `subprocess.run` 执行动作** —— 每个动作完全独立。
  这对智能体的**稳定性至关重要**（
  
  为什么“不需要维持一个运行中的 Shell 会话”如此重要？

迄今为止，大多数智能体都维持着一个持续运行的 Shell 会话——智能体发出的每个动作都在这个会话中执行。然而，这样做远非简单：

- **命令何时结束并不明确**。本质上，你只是把输入“粘贴”到 Shell 会话中并按下回车，但你何时停止读取输出？我们尝试过各种启发式方法（如监控进程 PID、观察 Shell 是否回到提示符等），但全都不可靠且容易出错。而 `mini` 智能体完全不需要这些复杂逻辑！
- **大模型生成的某些命令可能会直接杀死 Shell 会话**。一旦会话崩溃，后续所有操作都会失败——那该怎么办？
- **中断正在运行的命令也可能破坏 Shell 本身**，尤其会影响你后续想提取的所有输出内容。

`mini` 的做法完全不同：**它不维持任何运行中的 Shell 会话**。每个动作都作为一个独立的子进程执行（本质上就是调用 `subprocess.run`、`os.system` 或 `docker exec`）。

这意味着，智能体甚至无法通过 `cd` 切换目录，也无法通过 `export` 设置环境变量。但这其实**完全不是问题**！你只需在每个命令前加上 `cd /path/to/project` 或 `export FOO=bar` 即可。事实上，像 Claude 这样的大模型即使你不特别要求，也会主动这么做。
）。

- **完全线性的历史记录** —— 每一步仅将消息追加到下一轮提示中。
  这极大简化了调试过程，并能清晰了解大模型实际接收到的输入。

请使用 `mini-swe-agent`，如果你：

- 需要一个能在本地快速运行的命令行工具
- 希望智能体控制流极其简单
- 追求更快、更简单、更稳定的沙箱化及基准评测
- 正在进行微调（FT）或强化学习（RL），且不想过度拟合特定智能体框架

</details>

<table>

<tr>
  <td>
    <a href="https://mini-swe-agent.com/latest/usage/swebench/"><strong>批量推理</strong></a>
  </td>
  <td>
    <a href="https://mini-swe-agent.com/latest/usage/inspector/"><strong>轨迹浏览器</strong></a>
  </td>

<tr>
<td>

```python
agent = DefaultAgent(
    LitellmModel(model_name=...),
    LocalEnvironment(),
)
agent.run("写一个数独游戏")
```

</td>
<td>

* [快速入门](/quickstart/)
* [`mini`](/usage/mini/) 与 [`mini -v`](/usage/mini_v/)
* [全局配置](/advanced/global_configuration/)
* [YAML 配置文件](/advanced/yaml_configuration/)
* [进阶用法（Cookbook）](/advanced/cookbook/)
* [常见问题](/faq/)

</td>
</tr>
</table>

## 立即开始！

**选项 1：在虚拟环境中安装并运行**

```bash
pip install uv && uvx mini-it-agent [-v]
# 或
pip install pipx && pipx ensurepath && pipx run mini-it-agent [-v]
```

**选项 2：在当前环境中安装**

```bash
pip install mini-it-agent && mini [-v]
```* [快速入门指南](/quickstart/)
* [`mini`](/usage/mini/) 与 [`mini -v`](/usage/mini_v/) 详解
* [全局配置](/advanced/global_configuration/)
* [YAML 配置文件](/advanced/yaml_configuration/)
* [进阶用法（Cookbook）](/advanced/cookbook/)
* [常见问题](/faq/)
```



