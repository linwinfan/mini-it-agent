# 智能体控制流程

!!! abstract "理解默认智能体"

```
* 本指南展示了默认智能体的控制流程。
* 阅读完本节后，你就可以开始 [混搭与扩展 mini](cookbook.md) 了。
```

下图展示了 mini 智能体的控制流程：

<div align="center">
    <img src="../assets/mini_control_flow.svg" alt="智能体控制流程" style="max-width: 600px;" />
</div>

以下是实现该流程的代码：

??? note "默认智能体类"

```
- [在 GitHub 上查看](/src/miniitagent/agents/default.py)
- [API 参考](../reference/agents/default.md)

```python
--8<-- "src/miniitagent/agents/default.py"
```

```
本质上，`DefaultAgent.run` 方法会在一个循环中不断调用 `DefaultAgent.step`，直到智能体完成任务为止。

`step` 方法是智能体的核心，其执行流程如下：

1. **查询模型**：基于当前消息列表向模型请求响应（调用 `DefaultAgent.query`，进而调用 `Model.query`）  
2. **解析动作**：从模型响应中提取要执行的 Shell 命令（调用 `DefaultAgent.parse_action`）  
3. **执行动作**：在环境中运行该命令（调用 `DefaultAgent.execute_action`，进而调用 `Environment.execute`）  
4. **渲染观察结果**：使用模板生成观察消息（调用 `DefaultAgent.render_template`）  
5. **更新消息历史**：将观察结果添加到消息列表中

其中关键的部分在于**如何处理错误情况和任务完成条件**：  
我们使用两种异常来实现控制逻辑：`TerminatingException`（终止型异常）和 `NonTerminatingException`（非终止型异常）。

- **`TerminatingException`**：当智能体完成任务，或达到费用、步数等限制时抛出。  
- **`NonTerminatingException`**：当任务尚未完成，但需要继续循环时抛出。此时只需将一条新消息加入消息列表，让大语言模型（LM）了解当前状态即可。常见的两种情况包括：
  1. **`TimeoutError`**：动作执行超时（此时会显示部分输出）
  2. **`FormatError`**：模型输出中包含零个或多个动作（此时会显示错误提示）

`DefaultAgent.run` 方法会捕获这些异常，并通过向消息列表添加相应提示后继续循环：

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

**使用异常来控制流程**，比传递各种标志位和状态变量要简洁得多，尤其在扩展或继承智能体类时优势更为明显。

{% include-markdown "_footer.md" %}

