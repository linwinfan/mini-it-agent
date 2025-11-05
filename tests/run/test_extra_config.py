import os
from unittest.mock import patch

from miniitagent.run.extra.config import app, configure_if_first_time, edit, set, setup, unset


class TestConfigSetup:
    """使用各种输入测试 setup 函数。"""

    def test_setup_with_all_inputs(self, tmp_path):
        """测试用户提供了全部输入时的 setup 函数。"""
        config_file = tmp_path / ".env"

        with (
            patch("minisweagent.run.extra.config.global_config_file", config_file),
            patch("minisweagent.run.extra.config.prompt") as mock_prompt,
            patch("minisweagent.run.extra.config.console.print"),
        ):
            mock_prompt.side_effect = ["anthropic/claude-sonnet-4-5-20250929", "ANTHROPIC_API_KEY", "sk-test123"]

            setup()

            # Verify the file was created and contains the expected content
            assert config_file.exists()
            content = config_file.read_text()
            assert "MITA_MODEL_NAME='anthropic/claude-sonnet-4-5-20250929'" in content
            assert "ANTHROPIC_API_KEY='sk-test123'" in content
            assert "MITA_CONFIGURED='true'" in content

    def test_setup_with_model_only(self, tmp_path):
        """测试用户仅提供模型名称时的 setup 函数。"""
        config_file = tmp_path / ".env"

        with (
            patch("minisweagent.run.extra.config.global_config_file", config_file),
            patch("minisweagent.run.extra.config.prompt") as mock_prompt,
            patch("minisweagent.run.extra.config.console.print"),
        ):
            mock_prompt.side_effect = ["gpt-4", "", ""]

            setup()

            content = config_file.read_text()
            assert "MITA_MODEL_NAME='gpt-4'" in content
            assert "MITA_CONFIGURED='true'" in content
            # Should not contain any API key
            assert "ANTHROPIC_API_KEY" not in content
            assert "OPENAI_API_KEY" not in content

    def test_setup_with_empty_inputs(self, tmp_path):
        """测试用户提供空输入时的 setup 函数。"""
        config_file = tmp_path / ".env"

        with (
            patch("minisweagent.run.extra.config.global_config_file", config_file),
            patch("minisweagent.run.extra.config.prompt") as mock_prompt,
            patch("minisweagent.run.extra.config.console.print"),
        ):
            mock_prompt.side_effect = ["", "", ""]

            setup()

            content = config_file.read_text()
            # Should only have configured flag
            assert "MITA_CONFIGURED='true'" in content
            assert "MITA_MODEL_NAME" not in content

    def test_setup_with_existing_env_vars(self, tmp_path):
        """测试环境变量已存在时的 setup 函数。"""
        config_file = tmp_path / ".env"

        with (
            patch("minisweagent.run.extra.config.global_config_file", config_file),
            patch("minisweagent.run.extra.config.prompt") as mock_prompt,
            patch("minisweagent.run.extra.config.console.print"),
            patch.dict(os.environ, {"MITA_MODEL_NAME": "existing-model", "ANTHROPIC_API_KEY": "existing-key"}),
        ):
            # When prompted, user accepts defaults (existing values)
            mock_prompt.side_effect = ["existing-model", "ANTHROPIC_API_KEY", "existing-key"]

            setup()

            content = config_file.read_text()
            assert "MITA_MODEL_NAME='existing-model'" in content
            assert "ANTHROPIC_API_KEY='existing-key'" in content

    def test_setup_key_name_but_no_value(self, tmp_path):
        """测试用户提供了键名但未提供值时的 setup 函数。"""
        config_file = tmp_path / ".env"

        with (
            patch("minisweagent.run.extra.config.global_config_file", config_file),
            patch("minisweagent.run.extra.config.prompt") as mock_prompt,
            patch("minisweagent.run.extra.config.console.print") as mock_print,
        ):
            mock_prompt.side_effect = ["gpt-4", "OPENAI_API_KEY", ""]

            setup()

            content = config_file.read_text()
            assert "MITA_MODEL_NAME='gpt-4'" in content
            assert "MITA_CONFIGURED='true'" in content
            # 由于未提供值，不应包含 API 密钥
            assert "OPENAI_API_KEY" not in content
            mock_print.assert_any_call(
                "[bold red]API 密钥设置未完成。[/bold red] 如果您已通过环境变量配置了密钥，这完全没问题。"
            )


class TestConfigSet:
    """测试用于设置单个键值对的 set 函数。"""

    def test_set_with_both_arguments_provided(self, tmp_path):
        """测试 set 命令在同时提供了键和值作为参数时的行为。"""
        config_file = tmp_path / ".env"

        with patch("minisweagent.run.extra.config.global_config_file", config_file):
            set("MITA_MODEL_NAME", "anthropic/claude-sonnet-4-5-20250929")

            assert config_file.exists()
            content = config_file.read_text()
            assert "MITA_MODEL_NAME='anthropic/claude-sonnet-4-5-20250929'" in content

    def test_set_with_no_arguments_prompts_for_both(self, tmp_path):
        """测试 set 命令未提供参数时——应提示输入键和值。"""
        config_file = tmp_path / ".env"

        with (
            patch("minisweagent.run.extra.config.global_config_file", config_file),
            patch("minisweagent.run.extra.config.prompt") as mock_prompt,
        ):
            mock_prompt.side_effect = ["TEST_KEY", "test_value"]

            set(None, None)

            assert mock_prompt.call_count == 2
            mock_prompt.assert_any_call("请输入要设置的键：")
            mock_prompt.assert_any_call("请输入 TEST_KEY 的值：")

            content = config_file.read_text()
            assert "TEST_KEY='test_value'" in content

    def test_set_with_key_only_prompts_for_value(self, tmp_path):
        """测试 set 命令仅提供键时——应提示输入值。"""
        config_file = tmp_path / ".env"

        with (
            patch("minisweagent.run.extra.config.global_config_file", config_file),
            patch("minisweagent.run.extra.config.prompt") as mock_prompt,
        ):
            mock_prompt.return_value = "prompted_value"

            set("PROVIDED_KEY", None)

            mock_prompt.assert_called_once_with("请输入 PROVIDED_KEY 的值：")

            content = config_file.read_text()
            assert "PROVIDED_KEY='prompted_value'" in content

    def test_set_with_value_only_prompts_for_key(self, tmp_path):
        """测试 set 命令仅提供值时——应提示输入键。"""
        config_file = tmp_path / ".env"

        with (
            patch("minisweagent.run.extra.config.global_config_file", config_file),
            patch("minisweagent.run.extra.config.prompt") as mock_prompt,
        ):
            mock_prompt.return_value = "prompted_key"

            set(None, "PROVIDED_VALUE")

            mock_prompt.assert_called_once_with("请输入要设置的键：")

            content = config_file.read_text()
            assert "prompted_key='PROVIDED_VALUE'" in content

    def test_set_key_value(self, tmp_path):
        """测试设置键值对（用于兼容性的遗留测试）。"""
        config_file = tmp_path / ".env"

        with patch("minisweagent.run.extra.config.global_config_file", config_file):
            set("MITA_MODEL_NAME", "anthropic/claude-sonnet-4-5-20250929")

            assert config_file.exists()
            content = config_file.read_text()
            assert "MITA_MODEL_NAME='anthropic/claude-sonnet-4-5-20250929'" in content

    def test_set_api_key(self, tmp_path):
        """测试设置 API 密钥。"""
        config_file = tmp_path / ".env"

        with patch("minisweagent.run.extra.config.global_config_file", config_file):
            set("ANTHROPIC_API_KEY", "sk-anthropic-test-key")

            content = config_file.read_text()
            assert "ANTHROPIC_API_KEY='sk-anthropic-test-key'" in content

    def test_set_multiple_keys(self, tmp_path):
        """测试连续设置多个键。"""
        config_file = tmp_path / ".env"

        with patch("minisweagent.run.extra.config.global_config_file", config_file):
            set("MITA_MODEL_NAME", "gpt-4")
            set("OPENAI_API_KEY", "sk-openai-test")
            set("MITA_GLOBAL_COST_LIMIT", "10.00")

            content = config_file.read_text()
            assert "MITA_MODEL_NAME='gpt-4'" in content
            assert "OPENAI_API_KEY='sk-openai-test'" in content
            assert "MITA_GLOBAL_COST_LIMIT='10.00'" in content

    def test_set_overwrites_existing_key(self, tmp_path):
        """测试设置键时会覆盖已有值。"""
        config_file = tmp_path / ".env"
        config_file.write_text("MITA_MODEL_NAME=old-model\nOTHER_KEY=other-value\n")

        with patch("minisweagent.run.extra.config.global_config_file", config_file):
            set("MITA_MODEL_NAME", "new-model")

            content = config_file.read_text()
            assert "MITA_MODEL_NAME='new-model'" in content
            assert "old-model" not in content
            # 其他键应保持不变
            assert "OTHER_KEY=other-value" in content

    def test_set_with_empty_strings_via_prompt(self, tmp_path):
        """测试通过提示输入空字符串的情况。"""
        config_file = tmp_path / ".env"

        with (
            patch("minisweagent.run.extra.config.global_config_file", config_file),
            patch("minisweagent.run.extra.config.prompt") as mock_prompt,
        ):
            mock_prompt.side_effect = ["EMPTY_KEY", ""]

            set(None, None)

            content = config_file.read_text()
            assert "EMPTY_KEY=''" in content


class TestConfigUnset:
    """测试用于移除键值对的 unset 函数。"""

    def test_unset_with_argument_provided(self, tmp_path):
        """测试 unset 命令在提供了键作为参数时的行为。"""
        config_file = tmp_path / ".env"
        config_file.write_text("MITA_MODEL_NAME='gpt-4'\nOPENAI_API_KEY='sk-test123'\n")

        with patch("minisweagent.run.extra.config.global_config_file", config_file):
            unset("MITA_MODEL_NAME")

            content = config_file.read_text()
            assert "MITA_MODEL_NAME" not in content
            # 其他键应保留
            assert "OPENAI_API_KEY='sk-test123'" in content

    def test_unset_with_no_argument_prompts_for_key(self, tmp_path):
        """测试 unset 命令未提供参数时——应提示输入键。"""
        config_file = tmp_path / ".env"
        config_file.write_text("TEST_KEY='test_value'\nOTHER_KEY='other_value'\n")

        with (
            patch("minisweagent.run.extra.config.global_config_file", config_file),
            patch("minisweagent.run.extra.config.prompt") as mock_prompt,
        ):
            mock_prompt.return_value = "TEST_KEY"

            unset(None)

            mock_prompt.assert_called_once_with("请输入要删除的键：")

            content = config_file.read_text()
            assert "TEST_KEY" not in content
            assert "OTHER_KEY='other_value'" in content

    def test_unset_existing_key(self, tmp_path):
        """测试删除已存在的键（用于兼容性的遗留测试）。"""
        config_file = tmp_path / ".env"
        config_file.write_text("MITA_MODEL_NAME='gpt-4'\nOPENAI_API_KEY='sk-test123'\n")

        with patch("minisweagent.run.extra.config.global_config_file", config_file):
            unset("MITA_MODEL_NAME")

            content = config_file.read_text()
            assert "MITA_MODEL_NAME" not in content
            # 其他键应保留
            assert "OPENAI_API_KEY='sk-test123'" in content

    def test_unset_nonexistent_key(self, tmp_path):
        """测试删除不存在的键（不应报错）。"""
        config_file = tmp_path / ".env"
        config_file.write_text("MITA_MODEL_NAME='gpt-4'\n")

        with patch("minisweagent.run.extra.config.global_config_file", config_file):
            # 不应抛出异常
            unset("NONEXISTENT_KEY")

            content = config_file.read_text()
            # 原内容应保持不变
            assert "MITA_MODEL_NAME='gpt-4'" in content

    def test_unset_from_empty_file(self, tmp_path):
        """测试从空文件中删除键。"""
        config_file = tmp_path / ".env"
        config_file.write_text("")

        with patch("minisweagent.run.extra.config.global_config_file", config_file):
            # 不应抛出异常
            unset("ANY_KEY")

            # 文件应仍为空
            content = config_file.read_text()
            assert content == ""

    def test_unset_from_file_with_multiple_keys(self, tmp_path):
        """测试从含多个键的文件中删除一个键。"""
        config_file = tmp_path / ".env"
        config_file.write_text(
            "MITA_MODEL_NAME='anthropic/claude-sonnet-4-5-20250929'\n"
            "ANTHROPIC_API_KEY='sk-anthropic-key'\n"
            "OPENAI_API_KEY='sk-openai-key'\n"
            "MITA_CONFIGURED='true'\n"
        )

        with patch("minisweagent.run.extra.config.global_config_file", config_file):
            unset("ANTHROPIC_API_KEY")

            content = config_file.read_text()
            # 目标键应被移除
            assert "ANTHROPIC_API_KEY" not in content
            # 其他键应保留
            assert "MITA_MODEL_NAME='anthropic/claude-sonnet-4-5-20250929'" in content
            assert "OPENAI_API_KEY='sk-openai-key'" in content
            assert "MITA_CONFIGURED='true'" in content

    def test_unset_api_key_scenario(self, tmp_path):
        """测试专门删除 API 密钥的场景。"""
        config_file = tmp_path / ".env"
        config_file.write_text("MITA_MODEL_NAME='gpt-4'\nOPENAI_API_KEY='sk-old-key'\nMITA_CONFIGURED='true'\n")

        with patch("minisweagent.run.extra.config.global_config_file", config_file):
            unset("OPENAI_API_KEY")

            content = config_file.read_text()
            # API 密钥应被完全移除
            assert "OPENAI_API_KEY" not in content
            assert "sk-old-key" not in content
            # 其他配置应保留
            assert "MITA_MODEL_NAME='gpt-4'" in content
            assert "MITA_CONFIGURED='true'" in content

    def test_unset_configured_flag(self, tmp_path):
        """测试删除配置完成标志。"""
        config_file = tmp_path / ".env"
        config_file.write_text("MITA_MODEL_NAME='gpt-4'\nMITA_CONFIGURED='true'\n")

        with patch("minisweagent.run.extra.config.global_config_file", config_file):
            unset("MITA_CONFIGURED")

            content = config_file.read_text()
            # 配置标志应被移除
            assert "MITA_CONFIGURED" not in content
            # 模型配置应保留
            assert "MITA_MODEL_NAME='gpt-4'" in content


class TestConfigEdit:
    """测试 edit 函数。"""

    def test_edit_with_default_editor(self, tmp_path):
        """测试使用默认编辑器（nano）的 edit 函数。"""
        config_file = tmp_path / ".env"
        config_file.write_text("MITA_MODEL_NAME=test")

        with (
            patch("minisweagent.run.extra.config.global_config_file", config_file),
            patch("subprocess.run") as mock_run,
            patch.dict(os.environ, {}, clear=True),  # 清空 EDITOR 环境变量
        ):
            edit()

            mock_run.assert_called_once_with(["nano", config_file])

    def test_edit_with_custom_editor(self, tmp_path):
        """测试使用自定义编辑器的 edit 函数。"""
        config_file = tmp_path / ".env"
        config_file.write_text("MITA_MODEL_NAME=test")

        with (
            patch("minisweagent.run.extra.config.global_config_file", config_file),
            patch("subprocess.run") as mock_run,
            patch.dict(os.environ, {"EDITOR": "vim"}),
        ):
            edit()

            mock_run.assert_called_once_with(["vim", config_file])


class TestConfigureIfFirstTime:
    """测试 configure_if_first_time 函数。"""

    def test_configure_when_not_configured(self, tmp_path):
        """测试当 MITA_CONFIGURED 未设置时，应调用 setup。"""
        config_file = tmp_path / ".env"

        with (
            patch("minisweagent.run.extra.config.global_config_file", config_file),
            patch("minisweagent.run.extra.config.setup") as mock_setup,
            patch("minisweagent.run.extra.config.console.print") as mock_print,
            patch.dict(os.environ, {}, clear=True),  # 清空 MITA_CONFIGURED
        ):
            configure_if_first_time()

            mock_setup.assert_called_once()
            mock_print.assert_called()

    def test_skip_configure_when_already_configured(self, tmp_path):
        """测试当 MITA_CONFIGURED 已设置时，不应调用 setup。"""
        with (
            patch("minisweagent.run.extra.config.setup") as mock_setup,
            patch.dict(os.environ, {"MITA_CONFIGURED": "true"}),
        ):
            configure_if_first_time()

            mock_setup.assert_not_called()


class TestTyperAppIntegration:
    """测试 Typer 应用命令的直接集成。"""

    def test_set_command_via_typer(self, tmp_path):
        """通过 Typer 应用测试 set 命令。"""
        config_file = tmp_path / ".env"

        with (
            patch("minisweagent.run.extra.config.global_config_file", config_file),
            patch("typer.Option") as mock_option,
        ):
            # 模拟 typer Option 返回测试值
            mock_option.side_effect = (
                lambda default, **kwargs: "OPENAI_API_KEY" if "key" in str(kwargs) else "sk-test-key"
            )

            # 直接调用 set 函数（模拟应用调用方式）
            set("OPENAI_API_KEY", "sk-test-key")

            content = config_file.read_text()
            assert "OPENAI_API_KEY='sk-test-key'" in content

    def test_unset_command_via_typer(self, tmp_path):
        """通过 Typer 应用测试 unset 命令。"""
        config_file = tmp_path / ".env"
        config_file.write_text("OPENAI_API_KEY='sk-test-key'\nMITA_MODEL_NAME='gpt-4'\n")

        with patch("minisweagent.run.extra.config.global_config_file", config_file):
            # 直接调用 unset 函数（模拟应用调用方式）
            unset("OPENAI_API_KEY")

            content = config_file.read_text()
            assert "OPENAI_API_KEY" not in content
            assert "MITA_MODEL_NAME='gpt-4'" in content

    def test_app_help_contains_config_file_path(self):
        """测试应用帮助文本中是否包含配置文件路径。"""
        help_text = app.info.help
        assert help_text is not None
        assert "global_config_file" in help_text or ".env" in help_text

    def test_app_no_args_is_help(self):
        """测试应用在未提供参数时是否显示帮助。"""
        assert app.info.no_args_is_help is True