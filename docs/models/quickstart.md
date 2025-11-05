# 模型设置快速入门

!!! tip "设置说明"

```
* 大多数情况下，只需运行 `mini-extra config setup` 即可设置默认模型和 API 密钥。
  首次运行 `mini` 时应执行此操作。
* 默认支持通过 [`litellm`](https://github.com/BerriAI/litellm) 调用的绝大多数模型。
* 我们还支持通过 [OpenRouter](https://openrouter.ai/) 和 [Portkey](https://portkey.ai/) 使用模型。
```

## 设置 API 密钥

有多种方式设置 API 密钥：

* **推荐方式**：运行我们的设置脚本：`mini-extra config setup`。首次运行 `mini` 时会自动触发该脚本。
* 使用 `mini-extra config set ANTHROPIC_API_KEY <your-api-key>` 将密钥写入 `mini` 的 [配置文件](../advanced/global_configuration.md)。
* 通过环境变量导出密钥：`export ANTHROPIC_API_KEY=<your-api-key>`（如果未将该命令加入 `~/.bashrc` 或 `~/.zshrc` 等 shell 配置文件，重启终端后不会持久保留）。
* 如果只使用单一模型，也可以设置 `MITA_MODEL_API_KEY`（作为环境变量或写入配置文件）。该设置优先级高于其他所有密钥。
* 如果并行运行多个智能体，请参阅我们关于 [Anthropic 密钥轮换](../advanced/global_configuration.md) 的说明。

??? note "所有支持的 API 密钥名称"

```
我们使用 [`litellm`](https://github.com/BerriAI/litellm) 来支持大多数模型。
以下是 `litellm` 支持的所有 API 密钥名称列表：
```

ALEPH_ALPHA_API_KEY
ALEPHALPHA_API_KEY
ANTHROPIC_API_KEY
ANYSCALE_API_KEY
AZURE_AI_API_KEY
AZURE_API_KEY
AZURE_OPENAI_API_KEY
BASETEN_API_KEY
CEREBRAS_API_KEY
CLARIFAI_API_KEY
CLOUDFLARE_API_KEY
CO_API_KEY
CODESTRAL_API_KEY
COHERE_API_KEY
DATABRICKS_API_KEY
DEEPINFRA_API_KEY
DEEPSEEK_API_KEY
FEATHERLESS_AI_API_KEY
FIREWORKS_AI_API_KEY
FIREWORKS_API_KEY
FIREWORKSAI_API_KEY
GEMINI_API_KEY
GROQ_API_KEY
HUGGINGFACE_API_KEY
INFINITY_API_KEY
MARITALK_API_KEY
MISTRAL_API_KEY
NEBIUS_API_KEY
NLP_CLOUD_API_KEY
NOVITA_API_KEY
NVIDIA_NIM_API_KEY
OLLAMA_API_KEY
OPENAI_API_KEY
OPENAI_LIKE_API_KEY
OPENROUTER_API_KEY
OR_API_KEY
PALM_API_KEY
PERPLEXITYAI_API_KEY
PREDIBASE_API_KEY
PROVIDER_API_KEY
REPLICATE_API_KEY
TOGETHERAI_API_KEY
VOLCENGINE_API_KEY
VOYAGE_API_KEY
WATSONX_API_KEY
WX_API_KEY
XAI_API_KEY
XINFERENCE_API_KEY

```
此外，Portkey 模型使用 `PORTKEY_API_KEY` 环境变量。
```

## 选择模型

!!! note "模型名称与提供商"

```
我们通过 [`litellm`](https://github.com/BerriAI/litellm) 支持大多数模型。
完整的支持模型列表请参见 [litellm 官方文档](https://docs.litellm.ai/docs/providers)。
请务必在模型名称中包含提供商前缀，例如：`anthropic/claude-...`。
```

* **推荐方式**：运行 `mini-extra config setup`（首次使用 `mini` 时自动运行）可为你设置默认模型。
* 所有命令行接口均支持通过 `-m` 或 `--model` 指定模型名称。
* 此外，你也可以通过以下任一方式设置默认模型：
  - 运行 `mini-extra config set MITA_MODEL_NAME <model-name>`
  - 编辑全局 [配置文件](../advanced/global_configuration.md)（快捷命令：`mini-extra config edit`）
  - 设置环境变量 `MITA_MODEL_NAME`
* 你还可以在代理配置文件中设置模型（使用 `model` 下的 `model_name` 键）。
* 如果想使用本地模型，请参阅 [本地模型指南](local_models.md)。

!!! note "常用模型示例"

```
以下是一些热门模型示例：
```

anthropic/claude-sonnet-4-5-20250929
openai/gpt-5
openai/gpt-5-mini
gemini/gemini-2.5-pro
deepseek/deepseek-chat

```
??? note "所有支持的模型列表"

    以下是截至 2025 年 8 月 29 日 `litellm` 支持的所有模型名称。
    如需获取更新的模型列表，请查看 [`litellm` 的 model_prices_and_context_window.json 文件](https://github.com/BerriAI/litellm/blob/main/model_prices_and_context_window.json)。

    ```
    --8<-- "docs/data/all_models.txt"
    ```
```

要查找对应的 API 密钥，请参考上一节内容。

## 其它的模型设置

如需配置推理强度（reasoning effort）等参数，需编辑 [代理配置文件](../advanced/yaml_configuration.md)。
在较新版本中，运行 `mini` 时会打印出配置文件路径（输出中显示为 “agent config”）。

以下是一些示例：

=== "Temperature（温度）"

```yaml
`litellm` 允许通过 `model_kwargs` 键设置模型特定参数：

```yaml
model:
  model_name: "anthropic/claude-sonnet-4-5-20250929"
  model_kwargs:
    temperature: 0.0
```

注意：并非所有模型都支持 temperature 参数。

```
=== "GPT-5 推理强度"

```yaml
`litellm` 允许通过 `model_kwargs` 键设置模型特定参数：

```yaml
model:
  model_name: "gpt-5-mini"
  model_kwargs:
    drop_params: true
    reasoning_effort: "high"
    verbosity: "medium"
```

此处 `drop_params` 用于自动忽略模型不支持的参数。

```
=== "OpenRouter"

```yaml
此示例显式将模型类设为 `openrouter`（更多细节见下一节）。
同时显式指定了提供商，禁用自动切换（这在需要严格一致计费行为的场景下很有用，如基准测试），
但如果你只关心低延迟和高性价比，一般不推荐这样做。

```yaml
model:
  model_name: "moonshotai/kimi-k2-0905"
  model_class: "openrouter"
  model_kwargs:
    temperature: 0.0
    provider:
      allow_fallbacks: false
      only: ["Moonshot AI"]
```

```
=== "本地模型"

```yaml
通过 `litellm` 使用本地模型：

```yaml
model:
  model_name: "my-local-model"
  model_kwargs:
    custom_llm_provider: "openai"
    api_base: "https://..."
    ...
```

有关本地模型的更多细节，请参阅 [本地模型指南](local_models.md)。
特别注意：你需要为本地模型手动配置 token 成本。

```
## 模型类别（Model Classes）

我们通过不同的后端支持各类模型。  
默认情况下（仅指定模型名称时），系统会自动为你选择最佳后端。  
绝大多数情况下会默认使用 `litellm`（Anthropic 模型是特例，因其需要显式处理缓存断点）。

不过，你也可以通过 `--model-class` 命令行参数，或在智能体配置文件中设置 `model.model_class` 键（见上一节）来指定其他后端。

例如：

=== "OpenRouter 模型"

```bash
mini -m "moonshotai/kimi-k2-0905" --model-class openrouter
```

=== "Portkey 模型"

```bash
mini -m "claude-sonnet-4-5-20250929" --model-class portkey
```

支持的模型类别包括：

* **`litellm`**（[`LitellmModel`](../reference/models/litellm.md)）— **默认且推荐**。通过 [litellm](https://github.com/BerriAI/litellm) 支持绝大多数模型，包括 OpenAI、Anthropic、Google 等提供商。
* **`anthropic`**（[`AnthropicModel`](../reference/models/anthropic.md)）— 针对 Anthropic 模型的 `LitellmModel` 封装，增加了缓存断点处理功能。如果模型名包含 "anthropic"、"claude" 等关键词且未显式指定 `model_class`，则默认使用此类。
* **`openrouter`**（[`OpenRouterModel`](../reference/models/openrouter.md)）— 直接集成 [OpenRouter](https://openrouter.ai/) API，通过单一端点访问多种模型。
* **`portkey`**（[`PortkeyModel`](../reference/models/portkey.md)）— 集成 [Portkey](https://portkey.ai/)，提供增强的可观测性、缓存和路由功能。注意：成本计算仍由 `litellm` 处理。

此外，还有几种更特殊的模型类别可供使用：

* **`deterministic`**（[`DeterministicModel`](../reference/models/test_models.md)）— 返回预定义响应，用于测试和开发。
* **`miniitagent.models.extra.roulette.RouletteModel` 和 `miniitagent.models.extra.roulette.InterleavingModel`**（[`RouletteModel`](../reference/models/extra.md) 与 [`InterleavingModel`](../reference/models/extra.md)）— 每次查询时随机选择或交错使用多个已配置的模型。更多细节请参阅 [这篇博客文章](https://www.swebench.com/SWE-bench/blog/2025/08/19/mini-roulette/)。

和最后两个例子一样，你也可以指定任意自定义模型类的导入路径（即使该类尚未包含在 mini-SWE-agent 包中）。

--8<-- "docs/_footer.md"

