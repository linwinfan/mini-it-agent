import json
import logging
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Literal

import litellm
from tenacity import (
    before_sleep_log,
    retry,
    retry_if_not_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from miniitagent.models import GLOBAL_MODEL_STATS
from miniitagent.models.utils.cache_control import set_cache_control

logger = logging.getLogger("portkey_model")

try:
    from portkey_ai import Portkey
except ImportError:
    Portkey = None


@dataclass
class PortkeyModelConfig:
    model_name: str
    model_kwargs: dict[str, Any] = field(default_factory=dict)
    litellm_model_registry: Path | str | None = os.getenv("LITELLM_MODEL_REGISTRY_PATH")
    """我们目前使用 LiteLLM 来计算大模型（LLM）调用的费用。在这里，你可以向 LiteLLM 的模型注册表（model registry）中注册额外的模型。
    请注意，如果我们未来对 Portkey 的支持更好，并改变成本计算的方式，这一做法可能会发生变化。
    """
    litellm_model_name_override: str = ""
    """我们目前使用 LiteLLM 来计算成本。如果 Portkey 中的模型名称与 LiteLLM 所需的模型名称不一致，你可以在此处覆盖用于 LiteLLM 的模型名称。
    请注意，如果我们未来对 Portkey 的支持得到改进，并更改成本计算方式，这一做法可能会发生变化。
    """
    set_cache_control: Literal["default_end"] | None = None
    """设置显式的缓存控制标记，例如用于 Anthropic 模型。"""


class PortkeyModel:
    def __init__(self, **kwargs):
        if Portkey is None:
            raise ImportError(
                "要使用 PortkeyModel，需要安装 portkey-ai 软件包。请通过以下命令安装：pip install portkey-ai"
            )
        self.config = PortkeyModelConfig(**kwargs)
        self.cost = 0.0
        self.n_calls = 0
        if self.config.litellm_model_registry and Path(self.config.litellm_model_registry).is_file():
            litellm.utils.register_model(json.loads(Path(self.config.litellm_model_registry).read_text()))

        # Get API key from environment or raise error
        self._api_key = os.getenv("PORTKEY_API_KEY")
        if not self._api_key:
            raise ValueError(
                "需要 Portkey API 密钥。"
                "请通过环境变量 PORTKEY_API_KEY 进行设置。"
                "你可以通过操作手册了解如何永久设置该密钥。"
            )

        # Get virtual key from environment
        virtual_key = os.getenv("PORTKEY_VIRTUAL_KEY")

        # Initialize Portkey client
        client_kwargs = {"api_key": self._api_key}
        if virtual_key:
            client_kwargs["virtual_key"] = virtual_key

        self.client = Portkey(**client_kwargs)

    @retry(
        stop=stop_after_attempt(int(os.getenv("MITA_MODEL_RETRY_STOP_AFTER_ATTEMPT", "10"))),
        wait=wait_exponential(multiplier=1, min=4, max=60),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        retry=retry_if_not_exception_type((KeyboardInterrupt, TypeError, ValueError)),
    )
    def _query(self, messages: list[dict[str, str]], **kwargs):
        # return self.client.with_options(metadata={"request_id": request_id}).chat.completions.create(
        return self.client.chat.completions.create(
            model=self.config.model_name,
            messages=messages,
            **(self.config.model_kwargs | kwargs),
        )

    def query(self, messages: list[dict[str, str]], **kwargs) -> dict:
        if self.config.set_cache_control:
            messages = set_cache_control(messages, mode=self.config.set_cache_control)
        response = self._query(messages, **kwargs)
        response_for_cost_calc = response.model_copy()
        if self.config.litellm_model_name_override:
            if response_for_cost_calc.model:
                response_for_cost_calc.model = self.config.litellm_model_name_override
        prompt_tokens = response_for_cost_calc.usage.prompt_tokens
        if prompt_tokens is None:
            logger.warning(
                f"模型 {self.config.model_name} 的提示词（prompt）token 数为 None，已将其设为 0。完整响应内容：{response_for_cost_calc.model_dump()}"
            )
            prompt_tokens = 0
        total_tokens = response_for_cost_calc.usage.total_tokens
        completion_tokens = response_for_cost_calc.usage.completion_tokens
        if completion_tokens is None:
            logger.warning(
                f"模型 {self.config.model_name} 的补全（completion）token 数为 None，已将其设为 0。完整响应内容：{response_for_cost_calc.model_dump()}"
            )
            completion_tokens = 0
        if total_tokens - prompt_tokens - completion_tokens != 0:
            # This is most likely related to how portkey treats cached tokens: It doesn't count them towards the prompt tokens (?)
            logger.warning(
            f"警告：总 token 数 - 提示 token 数 - 补全 token 数 ≠ 0：{response_for_cost_calc.model_dump()}。"
            "这很可能是 Portkey 的一个 bug，或是与 LiteLLM 成本追踪机制不兼容所致。"
            "现将根据总 token 数和补全 token 数重新推算提示 token 数。建议你仔细核对相关费用。"
            f"完整响应内容：{response_for_cost_calc.model_dump()}"
            )
            response_for_cost_calc.usage.prompt_tokens = total_tokens - completion_tokens
        try:
            cost = litellm.cost_calculator.completion_cost(
                response_for_cost_calc, model=self.config.litellm_model_name_override or None
            )
        except Exception as e:
            logger.critical(
            f"在基于 {response_for_cost_calc.model_dump()} 为模型 {self.config.model_name} 计算成本时出错：{e}。"
            "请查阅文档中的相关部分。"
            "如果问题仍未解决，请联系管理员！"
            )
            raise
        assert cost >= 0.0, f"Cost is negative: {cost}"

        self.n_calls += 1
        self.cost += cost
        GLOBAL_MODEL_STATS.add(cost)

        return {
            "content": response.choices[0].message.content or "",
            "extra": {
                "response": response.model_dump(),
                "cost": cost,
            },
        }

    def get_template_vars(self) -> dict[str, Any]:
        return asdict(self.config) | {"n_model_calls": self.n_calls, "model_cost": self.cost}
