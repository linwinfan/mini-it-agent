<div align="center">

<h1 style="margin-bottom: 1ex;">仅 100 行代码却真正实用的 AI 智能体</h1>

</div>

`mini` 适合以下人群：

- **研究人员**：希望在 **[基准评测]**、**[微调]** 或强化学习（RL）中避免复杂假设、臃肿设计和意外行为
- **开发者**：喜欢像脚本一样 **简短、犀利、易读** 的工具
- **工程师**：需要一个 **极易沙箱化且可随处部署** 的系统

以下是其核心特点：

- **极致精简**：核心智能体仅 [100 行 Python 代码](/agents/default.py)（加上 [环境](/environments/local.py)、[模型](/models/litellm_model.py) 和 [脚本](/run/hello_world.py)，总计约 200 行）——无任何花哨依赖！
- **性能强大**：可高效完成几乎计算机的任何操作
- **便捷易用**：内置 UI，可作为日常运维与开发的瑞士军刀！
- **部署灵活**：除本地环境外，还支持 **Docker**、**Podman**、**Singularity**、**Apptainer** 等多种运行时
- **前沿技术**：使用先进技术开发

??? note "为何将 mini-SWE-agent 用于研究？"

```
事实上，mini-SWE-agent 具有以下优势：

- **除 Bash 外无任何工具** —— 甚至不使用大模型的工具调用（tool-calling）接口。
  这意味着它几乎可与任何模型兼容。
  在沙箱环境中运行时，也无需安装任何额外包——仅需 Bash 即可。
- **完全线性的历史记录** —— 智能体每一步仅将消息追加到对话历史中。
  因此，轨迹（trajectory）与传递给大模型的消息完全一致，极利于调试和微调。
- **通过 `subprocess.run` 执行动作** —— 每个动作完全独立（而非维持一个有状态的 Shell 会话）。
  这使得在沙箱中执行变得极其简单（只需将 `subprocess.run` 替换为 `docker exec`），并能轻松横向扩展。
  这一点真的[非常重要](faq.md#why-no-shell-session)，请相信我们。

正因如此，它成为理想的基线系统，让我们能将注意力聚焦于语言模型本身（而非智能体框架）。
```

??? note "为何将 mini-IT-agent 作为工具使用？"

```
有些智能体是过度拟合的研究产物，有些则是 UI 臃肿的前端怪物。

`mini` 旨在成为一个可轻松修改的工具，而非黑盒。

- **足够简洁**：一眼就能理解  
- **足够便捷**：可融入日常开发流程  
- **足够灵活**：易于扩展  

与其它智能体相比，它极度简化，原因在于：

- **除 Bash 外无任何工具** —— 不依赖大模型的工具调用接口。
  无需为智能体可能执行的每个具体操作（如创建 PR）实现自定义工具，而是完全依靠大模型自主利用 Shell 能力。
  想让它执行特定任务？只需告诉大模型自行解决，无需在智能体中实现。
- **通过 `subprocess.run` 执行动作** —— 每个动作完全独立。
  这对智能体的稳定性至关重要。
- **完全线性的历史记录** —— 每一步仅将消息追加到下一轮提示中。
  这极大简化了调试过程，并能清晰了解大模型实际接收到的输入。
```

??? note "该用 mini-SWE-agent "

```
请使用 `mini-swe-agent`，如果你：

- 需要一个能在本地快速运行的命令行工具  
- 希望智能体控制流极其简单  
- 追求更快、更简单、更稳定的沙箱化及基准评测  
- 正在进行微调（FT）或强化学习（RL），且不想过度拟合特定智能体框架  
- 需要提供智能体轨迹浏览器（trajectory browser）
```

</details>

<table>
<tr>
<td>
<a href="advanced/cookbook/"><strong>Python 接口</strong></a>
</td>
<td>
<a href="https://mini-swe-agent.com"><strong>更多文档</strong></a>
</td>
</tr>
<tr>
<td>
<pre><code class="language-python">agent = DefaultAgent(
    LitellmModel(model_name=...),
    LocalEnvironment(),
)
agent.run("写一个数独游戏")
</code></pre>
</td>
<td>
<ul>
<li><a href="quickstart">快速入门</a></li>
<li><a href="usage/mini"><code>mini</code></a></li>
<li><a href="faq">常见问题</a></li>
<li><a href="advanced/global_configuration">全局配置</a></li>
<li><a href="advanced/yaml_configuration">YAML 配置</a></li>
</ul>
</td>
</tr>
</table>

## 继续阅读：

<div class="grid cards">
  <a href="quickstart/" class="nav-card-link">
    <div class="nav-card">
      <div class="nav-card-header">
        <span class="material-icons nav-card-icon">launch</span>
        <span class="nav-card-title">安装与快速入门</span>
      </div>
      <p class="nav-card-description">开始使用 mini-IT-agent</p>
    </div>
  </a>

<a href="usage/mini/" class="nav-card-link">
    <div class="nav-card">
      <div class="nav-card-header">
        <span class="material-icons nav-card-icon">flash_on</span>
        <span class="nav-card-title">使用指南：简洁 UI</span>
      </div>
      <p class="nav-card-description">学习使用 <code>mini</code> 命令</p>
    </div>
  </a>

<a href="usage/mini_v/" class="nav-card-link">
    <div class="nav-card">
      <div class="nav-card-header">
        <span class="material-icons nav-card-icon">visibility</span>
        <span class="nav-card-title">使用指南：可视化 UI</span>
      </div>
      <p class="nav-card-description">通过 <code>mini -v</code> 体验可视化界面</p>
    </div>
  </a>

<a href="faq/" class="nav-card-link">
    <div class="nav-card">
      <div class="nav-card-header">
        <span class="material-icons nav-card-icon">help</span>
        <span class="nav-card-title">常见问题</span>
      </div>
      <p class="nav-card-description">常见问题与解答</p>
    </div>
  </a>

<a href="advanced/yaml_configuration/" class="nav-card-link">
    <div class="nav-card">
      <div class="nav-card-header">
        <span class="material-icons nav-card-icon">settings</span>
        <span class="nav-card-title">配置指南</span>
      </div>
      <p class="nav-card-description">设置并自定义你的智能体</p>
    </div>
  </a>

<a href="advanced/cookbook/" class="nav-card-link">
    <div class="nav-card">
      <div class="nav-card-header">
        <span class="material-icons nav-card-icon">fitness_center</span>
        <span class="nav-card-title">进阶用法</span>
      </div>
      <p class="nav-card-description">开始定制你的智能体！</p>
    </div>
  </a>
</div>

{% include-markdown "_footer.md" %}

