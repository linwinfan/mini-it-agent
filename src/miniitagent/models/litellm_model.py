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

logger = logging.getLogger("litellm_model")


@dataclass
class LitellmModelConfig:
    model_name: str
    model_kwargs: dict[str, Any] = field(default_factory=dict)
    litellm_model_registry: Path | str | None = os.getenv("LITELLM_MODEL_REGISTRY_PATH")
    set_cache_control: Literal["default_end"] | None = None
    """设置显式的缓存控制标记，例如用于 Anthropic 模型。"""


class LitellmModel:
    def __init__(self, *, config_class: type = LitellmModelConfig, **kwargs):
        self.config = config_class(**kwargs)
        self.cost = 0.0
        self.n_calls = 0
        if self.config.litellm_model_registry and Path(self.config.litellm_model_registry).is_file():
            litellm.utils.register_model(json.loads(Path(self.config.litellm_model_registry).read_text()))

    @retry(
        stop=stop_after_attempt(int(os.getenv("MITA_MODEL_RETRY_STOP_AFTER_ATTEMPT", "10"))),
        wait=wait_exponential(multiplier=1, min=4, max=60),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        retry=retry_if_not_exception_type(
            (
                litellm.exceptions.UnsupportedParamsError,
                litellm.exceptions.NotFoundError,
                litellm.exceptions.PermissionDeniedError,
                litellm.exceptions.ContextWindowExceededError,
                litellm.exceptions.APIError,
                litellm.exceptions.AuthenticationError,
                KeyboardInterrupt,
            )
        ),
    )
    def _query(self, messages: list[dict[str, str]], **kwargs):
        # Check if API key is available for common models
        model_name = self.config.model_name.lower()
        if "gpt" in model_name and not os.getenv("OPENAI_API_KEY"):
            config_dir = os.getenv("MITA_GLOBAL_CONFIG_DIR") or str(Path.home() / ".config/mini-it-agent")
            raise ValueError(
                f"OPENAI_API_KEY not found in environment variables.\n"
                f"Please create a .env file in your config directory with your API key.\n"
                f"Config directory: {config_dir}\n"
                f"Example .env content: OPENAI_API_KEY=your-api-key-here"
            )
        elif "claude" in model_name and not os.getenv("ANTHROPIC_API_KEY"):
            config_dir = os.getenv("MITA_GLOBAL_CONFIG_DIR") or str(Path.home() / ".config/mini-it-agent")
            raise ValueError(
                f"ANTHROPIC_API_KEY not found in environment variables.\n"
                f"Please create a .env file in your config directory with your API key.\n"
                f"Config directory: {config_dir}\n"
                f"Example .env content: ANTHROPIC_API_KEY=your-api-key-here"
            )

        try:
            return litellm.completion(
                model=self.config.model_name, messages=messages, **(self.config.model_kwargs | kwargs)
            )
        except litellm.exceptions.AuthenticationError as e:
            e.message += " 你可以参考用户操作手册永久设置你的 API 密钥。"
            raise e

    def query(self, messages: list[dict[str, str]], **kwargs) -> dict:
        if self.config.set_cache_control:
            messages = set_cache_control(messages, mode=self.config.set_cache_control)
        response = self._query(messages, **kwargs)
        try:
            cost = litellm.cost_calculator.completion_cost(response)
        except Exception as e:
            logger.critical(
                f"计算模型 {self.config.model_name} 的费用时出错：{e}。"
                "请用户操作手山中“更新模型注册表”章节："
                "若仍无法解决，请联系管理员寻求帮助！"
            )
            raise
        self.n_calls += 1
        assert cost >= 0.0, f"费用为负值: {cost}"
        self.cost += cost
        GLOBAL_MODEL_STATS.add(cost)
        return {
            "content": response.choices[0].message.content or "",  # type: ignore
            "extra": {
                "response": response.model_dump(),
            },
        }

    def get_template_vars(self) -> dict[str, Any]:
        return asdict(self.config) | {"n_model_calls": self.n_calls, "model_cost": self.cost}
