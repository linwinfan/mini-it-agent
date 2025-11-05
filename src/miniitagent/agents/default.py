"""基础代理类。

本质上，`DefaultAgent.run` 会循环调用 `DefaultAgent.step`，直到智能体完成其任务为止。

`step` 方法是该智能体的核心，它执行以下操作：

1. 基于当前的消息列表，向模型查询响应（调用 `DefaultAgent.query`，进而调用 `Model.query`）；
2. 解析模型的响应以提取动作（即要执行的 shell 命令）（调用 `DefaultAgent.parse_action`）；
3. 在环境中执行该动作（调用 `DefaultAgent.execute_action`，进而调用 `Environment.execute`）；
4. 使用 `DefaultAgent.render_template` 渲染观察结果消息；
5. 将观察结果添加到消息列表中。

其中有趣的部分在于我们如何处理错误情况和完成条件：我们使用两类异常来实现——`TerminatingException`（终止型异常）和 `NonTerminatingException`（非终止型异常）。

- 当智能体成功完成任务，或达到某种限制（如成本上限、步数上限等）时，会抛出 `TerminatingException`，表示整个流程应当终止。
- 当智能体尚未完成任务，但我们希望继续循环时，则抛出 `NonTerminatingException`。此时，我们只需向消息列表中添加一条新消息，以便大语言模型（LM）能感知到当前的新状态。我们通常用这种方式处理以下两种典型情况：
  - `TimeoutError`：动作执行时间过长（此时我们会展示已输出的部分结果）；
  - `FormatError`：语言模型的输出中包含零个或多个动作（此时我们会展示相应的格式错误信息）。

`DefaultAgent.run` 方法会捕获这些异常，并根据不同类型进行处理：将对应的错误或状态信息作为消息添加到消息列表，并决定是继续循环还是终止流程。

```python
while True:
    try:
        self.step()
    except NonTerminatingException as e:
        self.add_message("user", str(e))
    except TerminatingException as e:
        self.add_message("user", str(e))
        return type(e).__name__, str(e)
```

使用异常来控制流程，比通过传递各种标志位或状态要简洁得多，尤其是在对智能体进行扩展或继承时尤为明显。

"""

import re
import subprocess
from collections.abc import Callable
from dataclasses import asdict, dataclass

from jinja2 import StrictUndefined, Template

from miniitagent import Environment, Model
from miniitagent.utils.i18n import _
import chardet


@dataclass
class AgentConfig:
    # 默认设置是运行代理的最低要求。查看配置文件以获取改进的设置。
    system_template: str = "你是一个可以完成任何任务的助手。"
    instance_template: str = (
        "你的任务：{{task}}。请用三反引号回复一个shell命令。 "
        "要完成任务，shell命令输出的第一行必须是'COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT'。"
    )
    timeout_template: str = (
        "上一个命令 <command>{{action['action']}}</command> 已超时并被终止。\n"
        "命令的输出为：\n <output>\n{{output}}\n</output>\n"
        "请尝试另一个命令，并确保避免需要交互式输入的命令。"
    )
    format_error_template: str = "请始终在三反引号中提供恰好一个操作。"
    action_observation_template: str = "观察：{{output}}"
    step_limit: int = 0
    cost_limit: float = 3.0


class NonTerminatingException(Exception):
    """由代理可以处理的条件引发。"""


class FormatError(NonTerminatingException):
    """当语言模型的输出不符合预期格式时引发。"""


class ExecutionTimeoutError(NonTerminatingException):
    """当操作执行超时时引发。"""


class TerminatingException(Exception):
    """由终止代理的条件引发。"""


class Submitted(TerminatingException):
    """当语言模型声明代理已完成其任务时引发。"""


class LimitsExceeded(TerminatingException):
    """当代理达到其成本或步骤限制时引发。"""


class DefaultAgent:
    def __init__(self, model: Model, env: Environment, *, config_class: Callable = AgentConfig, **kwargs):
        self.config = config_class(**kwargs)
        self.messages: list[dict] = []
        self.model = model
        self.env = env
        self.extra_template_vars = {}

    def render_template(self, template: str, **kwargs) -> str:
        template_vars = asdict(self.config) | self.env.get_template_vars() | self.model.get_template_vars()
        return Template(template, undefined=StrictUndefined).render(
            **kwargs, **template_vars, **self.extra_template_vars
        )

    def add_message(self, role: str, content: str, **kwargs):
        self.messages.append({"role": role, "content": content, **kwargs})

    def run(self, task: str, **kwargs) -> tuple[str, str]:
        """运行 step() 直到代理完成。返回退出状态和消息"""
        self.extra_template_vars |= {"task": task, **kwargs}
        self.messages = []
        self.add_message("system", self.render_template(self.config.system_template),print=False)
        self.add_message("user", self.render_template(self.config.instance_template),print=False)
        while True:
            try:
                self.step()
            except NonTerminatingException as e:
                self.add_message("user", str(e))
            except TerminatingException as e:
                self.add_message("user", str(e))
                return type(e).__name__, str(e)

    def step(self) -> dict:
        """查询语言模型，执行操作，返回观察结果。"""
        return self.get_observation(self.query())

    def query(self) -> dict:
        """查询模型并返回响应。"""
        if 0 < self.config.step_limit <= self.model.n_calls or 0 < self.config.cost_limit <= self.model.cost:
            raise LimitsExceeded()
        response = self.model.query(self.messages)
        self.add_message("assistant", **response)
        return response

    def get_observation(self, response: dict) -> dict:
        """执行操作并返回观察结果。"""
        output = self.execute_action(self.parse_action(response))
        observation = self.render_template(self.config.action_observation_template, output=output)
        self.add_message("user", observation)
        return output

    def parse_action(self, response: dict) -> dict:
        """从消息中解析操作。返回操作。"""
        actions = re.findall(r"```bash\s*\n(.*?)\n```", response["content"], re.DOTALL)
        if len(actions) == 1:
            return {"action": actions[0].strip(), **response}
        raise FormatError(self.render_template(self.config.format_error_template, actions=actions))

    def execute_action(self, action: dict) -> dict:
        """执行操作并返回观察结果。"""
        try:
            output = self.env.execute(action["action"])
            if isinstance(output['output'], bytes):
                # print('输出的内容是二进制')
                detected = chardet.detect(output['output'])
                # print(f"探测编码结果：{detected}")
                encoding = detected['encoding'] or 'utf-8'
                output['output'] = output['output'].decode(encoding, errors="replace")
        except subprocess.TimeoutExpired as e:
            # Handle output decoding with proper encoding detection
            if e.output:
                if isinstance(e.output, bytes):
                    # Try UTF-8 first, then fall back to system encoding
                    try:
                        
                        #print(e.output)
                        detected = chardet.detect(e.output)
                        #print(detected)
                        encoding = detected['encoding'] or 'utf-8'
                        output = e.output.decode(encoding, errors="replace")
                    except UnicodeDecodeError:
                        import sys
                        output = e.output.decode(sys.getfilesystemencoding(), errors="replace")
                else:
                    output = str(e.output)
            else:
                output = ""
            raise ExecutionTimeoutError(
                self.render_template(self.config.timeout_template, action=action, output=output)
            )
        except TimeoutError:
            raise ExecutionTimeoutError(self.render_template(self.config.timeout_template, action=action, output=""))
        self.has_finished(output)
        return output

    def has_finished(self, output: dict[str, str]):
        """如果代理已完成其任务，则引发 Submitted 异常并附带最终输出。"""
        lines = output.get("output", "").lstrip().splitlines(keepends=True)
        if lines and lines[0].strip() in ["MINI_IT_AGENT_FINAL_OUTPUT", "COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT"]:
            raise Submitted("".join(lines[1:]))
