# 快速入门

!!! tip "安装选项"

```
=== "pip"

    使用 pip 在当前环境中安装 `mini`：

    ```bash
    pip install mini-swe-agent
    ```

    然后尝试我们的命令行界面：

    ```bash
    mini        # 简洁 UI
    mini -v     # 可视化 UI
    mini-extra  # 额外工具
    ```

=== "uv（隔离环境）"

    使用 `uv`/`uvx`（[安装指南](https://docs.astral.sh/uv/getting-started/installation/)）在隔离环境中安装并运行 `mini`。

    快速安装并运行：

    ```bash
    uvx mini-swe-agent          # 简洁 UI
    uvx mini-swe-agent -v       # 可视化 UI
    uvx --from mini-swe-agent mini-extra  # 额外工具
    ```

    永久安装：

    ```bash
    uv tool install mini-swe-agent
    # 然后即可使用
    mini        # 简洁 UI
    mini -v     # 可视化 UI
    mini-extra  # 额外工具
    ```

=== "pipx（隔离环境）"

    使用 pipx（[安装指南](https://pipx.pypa.io/stable/installation/)）在隔离环境中安装并运行 `mini`。

    快速安装并运行：

    ```bash
    # 简洁 UI
    pipx run mini-swe-agent
    # 可视化 UI
    pipx run mini-swe-agent -v
    # 额外工具
    pipx run --spec mini-swe-agent mini-extra
    ```

    或进行持久安装（推荐）：

    ```bash
    pipx install mini-swe-agent
    # 然后即可使用
    mini        # 简洁 UI
    mini -v     # 可视化 UI
    mini-extra  # 额外工具
    ```

    如果命令无法立即生效，可能需要运行 `pipx ensurepath`。

=== "从源码安装 / 开发模式"

    适用于开发或需要自定义智能体的场景：

    ```bash
    git clone https://github.com/SWE-agent/mini-swe-agent.git
    cd mini-swe-agent
    pip install -e .
    ```

    然后运行：

    ```bash
    mini        # 简洁 UI
    mini -v     # 可视化 UI
    mini-extra  # 额外工具
    ```

    也可直接运行指定的 [运行脚本](https://github.com/SWE-agent/mini-swe-agent/tree/main/src/miniitagent/run)：

    ```bash
    python src/miniitagent/run/hello_world.py
    ```

    如果你计划贡献代码，请同时安装开发依赖和 `pre-commit` 钩子：

    ```bash
    pip install -e '.[dev]'
    pip install pre-commit && pre-commit install
    ```

    可在项目根目录运行 `pytest -n auto` 验证安装是否成功。  
    该命令会并行运行所有测试（约需 3 分钟）。

    注意：部分额外依赖（主要位于 `.../extra/...` 目录中）默认不会安装。  
    若需完整功能，可运行 `pip install -e '.[full]'`。
```

!!! note "更新日志"

```
近期变更请参阅 [GitHub 发布日志](https://github.com/SWE-agent/mini-swe-agent/releases)。
```

!!! example "示例提示语"

```
尝试用以下示例提示语运行 mini-SWE-agent：

- 在 `sudoku` 文件夹中用 Python 实现一个数独求解器。确保代码结构模块化，并使用 pytest 编写充分的测试。
- 请在当前项目上运行 pytest，找出失败的单元测试并帮我修复。务必对最终方案进行测试。
- 请帮我为代码库添加简短的文档字符串和类型提示，以增强文档和类型注解。
```

## 模型

!!! note "首次运行 `mini` 时应完成模型设置"

```
* 如果错过了初始设置向导，请直接运行 `mini-extra config setup`
* 更多信息请参阅 [模型设置快速入门](models/quickstart.md)
* 如需使用本地模型，请参考此 [指南](models/local_models.md)

提示：请始终在模型名称中包含提供商前缀，例如 `anthropic/claude-...`。
```

!!! success "推荐使用哪些模型？"

```
我们推荐大多数任务使用 `anthropic/claude-sonnet-4-5-20250929`。  
对于 OpenAI 模型，推荐使用 `openai/gpt-5` 或 `openai/gpt-5-mini`。  
不同模型的性能得分可参见我们的 [SWE-bench（仅 Bash）](https://swebench.com) 排行榜。
```

