# 语言模型接口


* `litellm_model.py` —— [Litellm](https://github.com/BerriAI/litellm) 模型的封装（应支持绝大多数模型）。
* `anthropic.py` —— Anthropic 模型有一些特殊需求，因此我们为其提供了单独的接口。
* `test_models.py` —— 用于内部测试的确定性模型。
* `portkey_model.py` —— 通过 [Portkey](https://github.com/Portkey-AI/portkey-ai) 支持模型。
  注意：仍使用 `litellm` 来计算成本。

