import os
import warnings
from typing import Literal

from miniitagent.models.litellm_model import LitellmModel, LitellmModelConfig
from miniitagent.models.utils.cache_control import set_cache_control
from miniitagent.models.utils.key_per_thread import get_key_per_thread


class AnthropicModelConfig(LitellmModelConfig):
    set_cache_control: Literal["default_end"] | None = "default_end"
    """设置显式的缓存控制标记，例如用于 Anthropic 模型。"""


class AnthropicModel(LitellmModel):
    """此类目前仅作为 LitellmModel 类的一个轻量级封装。
    主要用于保持向后兼容性。
    除非显式指定，否则不会被 `get_model` 和 `get_model_class` 自动选中。
    """

    def __init__(self, *, config_class: type = AnthropicModelConfig, **kwargs):
        super().__init__(config_class=config_class, **kwargs)

    def query(self, messages: list[dict], **kwargs) -> dict:
        api_key = None
        # Legacy only
        if rotating_keys := os.getenv("ANTHROPIC_API_KEYS"):
            warnings.warn(
                "ANTHROPIC_API_KEYS 已弃用，未来将被移除。"
                "请直接使用 ANTHROPIC_API_KEY 环境变量。"
                "不再需要轮换密钥。"
            )
            api_key = get_key_per_thread(rotating_keys.split("::"))
        messages = set_cache_control(messages, mode="default_end")
        return super().query(messages, api_key=api_key, **kwargs)
