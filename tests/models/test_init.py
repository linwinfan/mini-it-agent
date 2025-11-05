import os
from unittest.mock import patch

import pytest

from miniitagent.models import GlobalModelStats, get_model, get_model_class, get_model_name
from miniitagent.models.test_models import DeterministicModel


class TestGetModelName:
    # 所有测试共用的配置 —— model_name 应为顶层字段，而非嵌套在 "model" 下
    CONFIG_WITH_MODEL_NAME = {"model_name": "config-model"}

    def test_input_model_name_takes_precedence(self):
        """测试显式传入的 input_model_name 优先级最高，覆盖所有其他来源。"""
        with patch.dict(os.environ, {"MITA_MODEL_NAME": "env-model"}):
            assert get_model_name("input-model", self.CONFIG_WITH_MODEL_NAME) == "input-model"

    def test_config_takes_precedence_over_env(self):
        """测试配置文件中的模型名优先级高于环境变量。"""
        with patch.dict(os.environ, {"MITA_MODEL_NAME": "env-model"}):
            assert get_model_name(None, self.CONFIG_WITH_MODEL_NAME) == "config-model"

    def test_env_var_fallback(self):
        """测试当未提供配置时，回退使用环境变量。"""
        with patch.dict(os.environ, {"MITA_MODEL_NAME": "env-model"}):
            assert get_model_name(None, {}) == "env-model"

    def test_config_fallback(self):
        """测试当输入和环境变量均缺失时，使用配置中的模型名。"""
        with patch.dict(os.environ, {}, clear=True):
            assert get_model_name(None, self.CONFIG_WITH_MODEL_NAME) == "config-model"

    def test_raises_error_when_no_model_configured(self):
        """测试当任何地方都未配置模型时，抛出 ValueError。"""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(
                ValueError, match="未设置默认模型。请运行 `mini-extra config setup` 进行设置。"
            ):
                get_model_name(None, {})

            with pytest.raises(
                ValueError, match="未设置默认模型。请运行 `mini-extra config setup` 进行设置。"
            ):
                get_model_name(None, None)


class TestGetModelClass:
    def test_anthropic_model_selection(self):
        """测试包含 Anthropic 关键词的模型名默认返回 LitellmModel。"""
        from miniitagent.models.litellm_model import LitellmModel

        for name in ["anthropic", "sonnet", "opus", "claude-sonnet", "claude-opus"]:
            assert get_model_class(name) == LitellmModel

    def test_litellm_model_fallback(self):
        """测试非 Anthropic 模型名也返回 LitellmModel。"""
        from miniitagent.models.litellm_model import LitellmModel

        for name in ["gpt-4", "gpt-3.5-turbo", "llama2", "random-model"]:
            assert get_model_class(name) == LitellmModel

    def test_partial_matches(self):
        """测试部分字符串匹配是否正确生效。"""
        from miniitagent.models.litellm_model import LitellmModel

        assert get_model_class("my-anthropic-model") == LitellmModel
        assert get_model_class("sonnet-latest") == LitellmModel
        assert get_model_class("opus-v2") == LitellmModel
        assert get_model_class("gpt-anthropic-style") == LitellmModel
        assert get_model_class("totally-different") == LitellmModel


class TestGetModel:
    def test_config_deep_copy(self):
        """测试 get_model 通过深拷贝保留原始配置不变。"""
        original_config = {"model_kwargs": {"api_key": "original"}, "outputs": ["test"]}

        with patch("minisweagent.models.get_model_class") as mock_get_class:
            mock_get_class.return_value = lambda **kwargs: DeterministicModel(outputs=["test"], model_name="test")
            get_model("test-model", original_config)
            assert original_config["model_kwargs"]["api_key"] == "original"
            assert "model_name" not in original_config

    def test_integration_with_compatible_model(self):
        """测试 get_model 与能处理额外参数的模型端到端正常工作。"""
        with patch("minisweagent.models.get_model_class") as mock_get_class:

            def compatible_model(**kwargs):
                # 仅保留 DeterministicModel 接受的参数，并提供默认值
                config_args = {k: v for k, v in kwargs.items() if k in ["outputs", "model_name"]}
                if "outputs" not in config_args:
                    config_args["outputs"] = ["default"]
                return DeterministicModel(**config_args)

            mock_get_class.return_value = compatible_model
            model = get_model("test-model", {"outputs": ["hello"]})
            assert isinstance(model, DeterministicModel)
            assert model.config.outputs == ["hello"]
            assert model.config.model_name == "test-model"

    def test_env_var_overrides_config_api_key(self):
        """测试 MITA_MODEL_API_KEY 环境变量会覆盖配置中的 api_key。"""
        with patch.dict(os.environ, {"MITA_MODEL_API_KEY": "env-key"}):
            config = {"model_kwargs": {"api_key": "config-key"}, "model_class": "litellm"}
            model = get_model("test-model", config)

            # LitellmModel 将 api_key 存储在 model_kwargs 中
            assert model.config.model_kwargs["api_key"] == "env-key"

    def test_config_api_key_used_when_no_env_var(self):
        """测试当未设置环境变量时，使用配置中的 api_key。"""
        with patch.dict(os.environ, {}, clear=True):
            config = {"model_kwargs": {"api_key": "config-key"}, "model_class": "litellm"}
            model = get_model("test-model", config)

            # LitellmModel 将 api_key 存储在 model_kwargs 中
            assert model.config.model_kwargs["api_key"] == "config-key"

    def test_env_var_sets_api_key_when_no_config_key(self):
        """测试当配置中没有 api_key 时，使用 MITA_MODEL_API_KEY 环境变量。"""
        with patch.dict(os.environ, {"MITA_MODEL_API_KEY": "env-key"}):
            config = {"model_class": "litellm"}
            model = get_model("test-model", config)

            # LitellmModel 将 api_key 存储在 model_kwargs 中
            assert model.config.model_kwargs["api_key"] == "env-key"

    def test_no_api_key_when_none_provided(self):
        """测试当环境变量和配置均未提供 api_key 时，不设置该字段。"""
        with patch.dict(os.environ, {}, clear=True):
            config = {"model_class": "litellm"}
            model = get_model("test-model", config)

            # LitellmModel 在未提供时不应包含 api_key
            model_kwargs = getattr(model.config, "model_kwargs", {})
            assert "api_key" not in model_kwargs

    def test_get_deterministic_model(self):
        """测试 get_model 可通过 model_class 参数实例化 DeterministicModel。"""
        config = {"outputs": ["hello", "world"], "cost_per_call": 2.0}
        model = get_model("test-model", config | {"model_class": "deterministic"})

        assert isinstance(model, DeterministicModel)
        assert model.config.outputs == ["hello", "world"]
        assert model.config.cost_per_call == 2.0
        assert model.config.model_name == "test-model"


class TestGlobalModelStats:
    def test_prints_cost_limit_when_set(self, capsys):
        """测试当设置了 MITA_GLOBAL_COST_LIMIT 时，会打印费用限额。"""
        with patch.dict(os.environ, {"MITA_GLOBAL_COST_LIMIT": "5.5"}, clear=True):
            GlobalModelStats()
            captured = capsys.readouterr()
            assert "全局费用/调用次数限额：$5.5000 / 0" in captured.out

    def test_prints_call_limit_when_set(self, capsys):
        """测试当设置了 MITA_GLOBAL_CALL_LIMIT 时，会打印调用次数限额。"""
        with patch.dict(os.environ, {"MITA_GLOBAL_CALL_LIMIT": "10"}, clear=True):
            GlobalModelStats()
            captured = capsys.readouterr()
            assert "全局费用/调用次数限额：$0.0000 / 10" in captured.out

    def test_prints_both_limits_when_both_set(self, capsys):
        """测试当同时设置了两个环境变量时，会打印两项限额。"""
        with patch.dict(os.environ, {"MITA_GLOBAL_COST_LIMIT": "2.5", "MITA_GLOBAL_CALL_LIMIT": "5"}, clear=True):
            GlobalModelStats()
            captured = capsys.readouterr()
            assert "全局费用/调用次数限额：$2.5000 / 5" in captured.out

    def test_no_print_when_silent_startup_set(self, capsys):
        """测试当设置了 MITA_SILENT_STARTUP 时，不打印限额信息。"""
        with patch.dict(
            os.environ,
            {"MITA_GLOBAL_COST_LIMIT": "5.0", "MITA_GLOBAL_CALL_LIMIT": "10", "MITA_SILENT_STARTUP": "1"},
            clear=True,
        ):
            GlobalModelStats()
            captured = capsys.readouterr()
            assert "全局费用/调用次数限额" not in captured.out

    def test_no_print_when_no_limits_set(self, capsys):
        """测试当未设置任何限额时，不打印信息。"""
        with patch.dict(os.environ, {}, clear=True):
            GlobalModelStats()
            captured = capsys.readouterr()
            assert "全局费用/调用次数限额" not in captured.out

    def test_no_print_when_limits_are_zero(self, capsys):
        """测试当限额显式设为 0 时，不打印信息。"""
        with patch.dict(os.environ, {"MITA_GLOBAL_COST_LIMIT": "0", "MITA_GLOBAL_CALL_LIMIT": "0"}, clear=True):
            GlobalModelStats()
            captured = capsys.readouterr()
            assert "全局费用/调用次数限额" not in captured.out