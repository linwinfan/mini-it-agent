"""本文件提供了用于选择模型的便捷函数。
如果你在运行脚本中已显式指定模型，则可以完全忽略此文件。
"""

import copy
import importlib
import os
import threading

from miniitagent import Model


class GlobalModelStats:
    """Global model statistics tracker with optional limits."""

    def __init__(self):
        self._cost = 0.0
        self._n_calls = 0
        self._lock = threading.Lock()
        self.cost_limit = float(os.getenv("MITA_GLOBAL_COST_LIMIT", "0"))
        self.call_limit = int(os.getenv("MITA_GLOBAL_CALL_LIMIT", "0"))
        if (self.cost_limit > 0 or self.call_limit > 0) and not os.getenv("MITA_SILENT_STARTUP"):
            print(f"全局 费用/调用次数 限制： ${self.cost_limit:.4f} / {self.call_limit}")

    def add(self, cost: float) -> None:
        """添加一次模型调用及其费用，并检查是否超出限制。"""
        with self._lock:
            self._cost += cost
            self._n_calls += 1
        if 0 < self.cost_limit < self._cost or 0 < self.call_limit < self._n_calls + 1:
            raise RuntimeError(f"全局 费用/调用次数 已超限额： ${self._cost:.4f} / {self._n_calls + 1}")

    @property
    def cost(self) -> float:
        return self._cost

    @property
    def n_calls(self) -> int:
        return self._n_calls


GLOBAL_MODEL_STATS = GlobalModelStats()


def get_model(input_model_name: str | None = None, config: dict | None = None) -> Model:
    """根据任意类型的用户输入或配置设置，获取一个已初始化的模型对象。"""
    resolved_model_name = get_model_name(input_model_name, config)
    if config is None:
        config = {}
    config = copy.deepcopy(config)
    config["model_name"] = resolved_model_name

    model_class = get_model_class(resolved_model_name, config.pop("model_class", ""))

    if (from_env := os.getenv("MITA_MODEL_API_KEY")) and not str(type(model_class)).endswith("DeterministicModel"):
        config.setdefault("model_kwargs", {})["api_key"] = from_env

    if (
        any(s in resolved_model_name.lower() for s in ["anthropic", "sonnet", "opus", "claude"])
        and "set_cache_control" not in config
    ):
        # Select cache control for Anthropic models by default
        config["set_cache_control"] = "default_end"

    return model_class(**config)


def get_model_name(input_model_name: str | None = None, config: dict | None = None) -> str:
    """根据任意类型的用户输入或配置设置，获取模型名称。"""
    if config is None:
        config = {}
    if input_model_name:
        return input_model_name
    if from_config := config.get("model_name"):
        return from_config
    if from_env := os.getenv("MITA_MODEL_NAME"):
        return from_env
    raise ValueError("未设置默认模型。请参考用户操作手册来配置一个默认模型。")


_MODEL_CLASS_MAPPING = {
    "anthropic": "minisweagent.models.anthropic.AnthropicModel",
    "litellm": "minisweagent.models.litellm_model.LitellmModel",
    "openrouter": "minisweagent.models.openrouter_model.OpenRouterModel",
    "portkey": "minisweagent.models.portkey_model.PortkeyModel",
    "deterministic": "minisweagent.models.test_models.DeterministicModel",
}


def get_model_class(model_name: str, model_class: str = "") -> type:
    """选择最合适的模型类。

    如果提供了 model_class（可以是快捷名称，也可以是完整导入路径，
    例如 "anthropic" 或 "minisweagent.models.anthropic.AnthropicModel"），
    则优先使用该 model_class，而忽略 model_name。
    否则，将根据 model_name 自动选择最匹配的模型类。
    """
    if model_class:
        full_path = _MODEL_CLASS_MAPPING.get(model_class, model_class)
        try:
            module_name, class_name = full_path.rsplit(".", 1)
            module = importlib.import_module(module_name)
            return getattr(module, class_name)
        except (ValueError, ImportError, AttributeError):
            msg = f"未知的模型类：{model_class}（已解析为 {full_path}，可用的模型类包括：{_MODEL_CLASS_MAPPING}）"
            raise ValueError(msg)

    # Default to LitellmModel
    from miniitagent.models.litellm_model import LitellmModel

    return LitellmModel
