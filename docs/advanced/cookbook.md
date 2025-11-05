# 使用指南（Cookbook）

!!! abstract "混搭与扩展 mini"

```
* 本指南展示了如何混合使用 `mini` 代理的不同组件，以创建你自己的定制版本。
* 建议先阅读 [默认代理的控制流程](control_flow.md)。
```

!!! note "开发环境设置"

```
请务必先按照 [quickstart.md](../quickstart.md) 中的开发环境设置说明进行配置。
```

我们提供了多个不同的代理入口点，
例如 [Hello World 示例](/run/hello_world.py)，
或调用 `mini` 命令时使用的 [默认入口点](/run/mini.py)。

如果现有配置无法满足你的需求，想要打造自己的定制版本？
只需按照以下“配方”操作：

1. **你需要什么样的控制流程？**
   选择一个 [代理类](/agents)（例如：[最简示例](/agents/default.py)，[带人工干预的版本](/agents/interactive.py)）
2. **动作应如何执行？**
   选择一个 [环境类](/environments)（例如：[本地执行](/environments/local.py)，或 [Docker 执行](/environments/docker.py)）
3. **如何调用大语言模型？**
   选择一个 [模型类](/models)（例如：[litellm 封装](/models/litellm_model.py)）
4. **如何启动代理？**
   在一个 [运行脚本](/run) 中将上述组件组合在一起，可选择从 [配置文件](/config) 读取参数（例如：[Hello World](/run/hello_world.py)，或 [`mini` 入口点](/run/mini.py)）

我们的目标是让所有组件保持足够简单，同时提供丰富的组合选项——足以覆盖你可能需要的大部分场景。

你可以通过设置环境变量 `MITA_DEFAULT_RUN` 为你的运行脚本的导入路径，来覆盖默认入口点。

---

## 混搭组合

### 模型（Models）

=== "Hello World（使用自动模型选择）"

```python
from miniitagent.agents.default import DefaultAgent
from miniitagent.models import get_model
from miniitagent.environments.local import LocalEnvironment

model_name = "anthropic/claude-sonnet-4-5-20250929"

agent = DefaultAgent(
    get_model(model_name=model_name),
    LocalEnvironment(),
)
agent.run(task)
```

=== "Hello World（Anthropic 原生）"

```python
from miniitagent.agents.default import DefaultAgent
from miniitagent.models.anthropic_model import AnthropicModel
from miniitagent.environments.local import LocalEnvironment

model_name = "anthropic/claude-sonnet-4-5-20250929"

agent = DefaultAgent(
    AnthropicModel(model_name=model_name),
    LocalEnvironment(),
)
agent.run(task)
```

=== "Hello World（Litellm）"

```python
from miniitagent.agents.default import DefaultAgent
from miniitagent.models.litellm_model import LitellmModel
from miniitagent.environments.local import LocalEnvironment

model_name = "gpt-4o"

agent = DefaultAgent(
    LitellmModel(model_name=model_name),
    LocalEnvironment(),
)
agent.run(task)
```

### 环境（Environments）

=== "本地执行的 Hello World"

```python
from miniitagent.environments.local import LocalEnvironment

agent = DefaultAgent(
    LitellmModel(model_name=model_name),
    LocalEnvironment(),
)
```

=== "Docker 执行的 Hello World"

```python
from miniitagent.environments.docker import DockerEnvironment

agent = DefaultAgent(
    LitellmModel(model_name=model_name),
    DockerEnvironment(),
)
```

### 代理（Agents）

=== "默认代理"

```python
from miniitagent.agents.default import DefaultAgent
from miniitagent.models import get_model
from miniitagent.environments.local import LocalEnvironment

agent = DefaultAgent(
    get_model(model_name=model_name),
    LocalEnvironment(),
)
```

=== "带人工干预的代理"

```python
from miniitagent.agents.interactive import InteractiveAgent
from miniitagent.models import get_model
from miniitagent.environments.local import LocalEnvironment

agent = InteractiveAgent(
    LitellmModel(model_name=model_name),
    LocalEnvironment(),
)
```

=== "带人工干预的文本界面代理"

```python
from miniitagent.agents.interactive_textual import TextualAgent
from miniitagent.models import get_model
from miniitagent.environments.local import LocalEnvironment

agent = TextualAgent(
    LitellmModel(model_name=model_name),
    LocalEnvironment(),
)
```

---

## 高级用法

### 自定义执行逻辑

**示例：让智能体支持调用 Python 函数作为动作**

=== "通过继承智能体类实现"

```python
from miniitagent.agents.default import DefaultAgent
import shlex

def python_function(*args) -> dict:
    ...
    return {"output": "..."}

class AgentWithPythonFunctions(DefaultAgent):
    def execute_action(self, action: dict) -> dict:
        if action["action"].startswith("python_function"):
            args = shlex.split(action["action"].removeprefix("python_function").strip())
            return python_function(*args)
        return super().execute_action(action)
```

=== "通过继承环境类实现"

```python
from miniitagent.agents.default import DefaultAgent
import shlex

def python_function(*args) -> dict:
    ...
    return {"output": "..."}

class EnvironmentWithPythonFunctions(LocalEnvironment):
    def execute(self, command: str, cwd: str = "") -> dict:
        if command.startswith("python_function"):
            args = shlex.split(command.removeprefix("python_function").strip())
            return python_function(*args)
        return super().execute(command, cwd)

agent = DefaultAgent(
    LitellmModel(model_name=model_name),
    EnvironmentWithPythonFunctions(),
)
```

---

**示例：当执行 `submit` 命令时终止代理**

=== "通过继承智能体类实现"

```python
from miniitagent.agents.default import DefaultAgent, Submitted

class AgentQuitsOnSubmit(DefaultAgent):
    def execute_action(self, action: dict) -> dict:
        if action["action"] == "submit":
            # `Submitted` 异常会被代理捕获，并打印最终输出。
            raise Submitted("The agent has finished its task.")
        return super().execute_action(action)
```

=== "通过继承环境类实现"

```python
from miniitagent.agents.default import DefaultAgent, Submitted
from miniitagent.environments.local import LocalEnvironment

class EnvironmentQuitsOnSubmit(LocalEnvironment):
    def execute(self, command: str, cwd: str = "") -> dict:
        if command == "submit":
            raise Submitted("The agent has finished its task.")
        return super().execute(command, cwd)

agent = DefaultAgent(
    LitellmModel(model_name=model_name),
    EnvironmentQuitsOnSubmit(),
)
```

---

**示例：在执行前验证动作（也展示了如何扩展配置类）**

=== "通过继承代理类实现"

```python
import re
from dataclasses import dataclass
from miniitagent.agents.default import (
    DefaultAgent, NonTerminatingException, DefaultAgentConfig
)

@dataclass
class ValidatingAgentConfig(DefaultAgentConfig):
    forbidden_patterns: list[str] = [
        r"rm -rf /",
        r"sudo.*passwd",
        r"mkfs\.",
    ]

class ValidatingAgent(DefaultAgent):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs, config_class=ValidatingAgentConfig)

    def execute_action(self, action: dict) -> dict:
        for pattern in self.config.forbidden_patterns:
            if re.search(pattern, action["action"], re.IGNORECASE):
                raise NonTerminatingException("Action blocked")
        return super().execute_action(action)
```

=== "通过继承环境类实现"

```python
import re
from dataclasses import dataclass
from miniitagent.agents.default import (
    DefaultAgent, NonTerminatingException, DefaultAgentConfig
)
from miniitagent.environments.local import LocalEnvironment

@dataclass
class EnvironmentWithForbiddenPatternsConfig(LocalEnvironmentConfig):
    forbidden_patterns: list[str] = [
        r"rm -rf /",
        r"sudo.*passwd",
        r"mkfs\.",
    ]

class EnvironmentWithForbiddenPatterns(LocalEnvironment):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs, config_class=EnvironmentWithForbiddenPatternsConfig)

    def execute(self, command: str, cwd: str = "") -> dict:
        for pattern in self.config.forbidden_patterns:
            if re.search(pattern, command, re.IGNORECASE):
                raise NonTerminatingException("Action blocked")
        return super().execute(command, cwd)

agent = DefaultAgent(
    LitellmModel(model_name=model_name),
    EnvironmentWithForbiddenPatterns(),
)
```

---

### 在 Ray 上运行 mini-it-agent

[这篇博客文章](https://www.anyscale.com/blog/massively-parallel-agentic-simulations-with-ray)
介绍了如何使用 Ray 并行运行多个实例。

{% include-markdown "_footer.md" %}

