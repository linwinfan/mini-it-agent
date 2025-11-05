# 本地模型

!!! abstract "概述"

```
* 本指南介绍如何设置本地模型。
* 请先熟悉 [快速入门指南](../quickstart.md)。
* 同时建议快速浏览 [全局配置指南](../advanced/global_configuration.md) 以了解全局配置，
  以及 [YAML 配置文件指南](../advanced/yaml_configuration.md)。
```

## 使用 litellm

目前，所有模型均通过 [`litellm`](https://www.litellm.ai/) 支持。

使用本地模型时，通常需要向 `litellm` 调用传递一些额外参数。
这些参数通过 `model_kwargs` 字典传入，该字典会直接传递给 `litellm.completion`。

换句话说，我们调用 litellm 的方式如下：

```python
litellm.completion(
    model=model_name,
    messages=messages,
    **model_kwargs
)
```

你可以在代理配置文件中设置 `model_kwargs`，例如：

??? note "默认配置文件"

```yaml
--8<-- "src/miniitagent/config/mini.yaml"
```

在该文件末尾的 `model` 部分，你可以添加如下内容：

```yaml
model:
  model_name: "my-local-model"
  model_kwargs:
    custom_llm_provider: "openai"
    api_base: "https://..."
    ...
  ...
```

!!! tip "覆盖默认的 `mini` 配置文件"

```
你可以通过设置 `MITA_MINI_CONFIG_PATH` 指定自定义的默认配置文件路径，
从而覆盖内置的 `mini.yaml`。
更多详情请参阅 [全局配置指南](../advanced/global_configuration.md)。
```

如果上述方法仍无法满足需求，我们的模型类设计得非常简洁，易于修改：

??? note "完整的模型类代码"

```
- [API 参考](../reference/models/litellm.md)

```python
--8<-- "src/miniitagent/models/litellm_model.py"
```

```
另一个你很可能需要处理的问题是**成本计算**。  
`litellm` 提供两种方式来解决：

1. 搭建一个 **litellm 代理服务器**（可全面控制所有大模型调用）
2. **更新模型注册表**（见下节）

### 更新模型注册表

LiteLLM 的模型成本和元数据来自 [此文件](https://github.com/BerriAI/litellm/blob/main/model_prices_and_context_window.json)。  
如果你所需的模型未包含在内，或数据已过时，可通过自定义注册表文件进行覆盖或补充。

模型注册表 JSON 文件需遵循 LiteLLM 的格式，例如：

```json
{
  "my-custom-model": {
    "max_tokens": 4096,
    "input_cost_per_token": 0.0001,
    "output_cost_per_token": 0.0002,
    "litellm_provider": "openai",
    "mode": "chat"
  },
  "my-local-model": {
    "max_tokens": 8192,
    "input_cost_per_token": 0.0,
    "output_cost_per_token": 0.0,
    "litellm_provider": "ollama",
    "mode": "chat"
  }
}
```

!!! warning "模型名称区分大小写"

```
模型名称是大小写敏感的，请确保名称完全匹配。
```

设置模型注册表路径有两种方式：

1. 通过环境变量 `LITELLM_MODEL_REGISTRY_PATH` 设置
   （例如：`mini-extra config set LITELLM_MODEL_REGISTRY_PATH /path/to/model_registry.json`）
2. 在代理配置文件中设置 `litellm_model_registry`：

```yaml
model:
  litellm_model_registry: "/path/to/model_registry.json"
  ...
...
```


--8<-- "docs/_footer.md"

