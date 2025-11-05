# CLAUDE.md

此文件为 Claude Code (claude.ai/code) 在此代码库中工作时提供指导。

## 项目概述

mini-swe-agent 是一个极简的AI软件工程代理，能够解决GitHub问题和其他编码任务。它采用清晰的Agent-Model-Environment架构，核心代码仅约100行。

关键特性：
- **极简**: 核心代理逻辑仅约100行Python代码
- **强大**: 在SWE-bench验证基准上解决超过70%的GitHub问题
- **灵活**: 支持多种执行环境（本地、Docker、Singularity等）
- **多模型**: 通过LiteLLM集成支持任何LLM
- **用户友好**: 提供简单REPL和富文本Textual UI两种界面

## 常用开发命令

### 设置和安装
```bash
# 安装开发模式（包含所有依赖）
uv pip install -e .[dev]

# 仅安装运行时依赖
uv pip install -e .
```

### 运行代理
```bash
# 基本REPL界面
uv run mini

# 可视化Textual界面
uv run mini -v

# 使用特定模型运行
uv run mini -m gpt-4o

# 使用自定义配置运行
uv run mini -c ./config/custom.yaml
```

### 测试
```bash
# 运行所有测试
uv run pytest

# 运行特定测试文件
uv run pytest tests/agents/test_default.py

# 运行带覆盖率的测试
uv run pytest --cov=miniitagent

# 并行运行测试
uv run pytest -n auto

# 运行慢速测试（标记为 @pytest.mark.slow）
uv run pytest -k "slow"
```

### 代码质量和格式化
```bash
# 运行linter和格式化器
uv run ruff check .
uv run ruff format .

# 手动运行pre-commit钩子
uv run pre-commit run --all-files
```

### 文档
```bash
# 本地构建文档
uv run mkdocs serve

# 构建静态文档
uv run mkdocs build
```

### 打包
```bash
# 构建可执行文件（Windows）
uv run python scripts/build_exe.py

# 构建单目录模式（包含EXE和依赖文件，便于调试）
uv run python scripts/build_exe.py --no-onefile -o dist

# 构建单文件模式（默认行为，向后兼容）
uv run python scripts/build_exe.py --onefile -o mini-it-agent.exe
```

**重要提示**：打包后的EXE仍然需要API密钥配置。请在以下位置创建`.env`文件：

- **Windows**: `%APPDATA%\mini-it-agent\mini-it-agent\.env`
- **Linux/macOS**: `~/.config/mini-it-agent/.env`

示例`.env`文件内容：
```env
OPENAI_API_KEY=your-openai-api-key-here
# 或
ANTHROPIC_API_KEY=your-anthropic-api-key-here
```

## 代码架构

### 核心组件

1. **代理层** (`src/miniitagent/agents/`)
   - `DefaultAgent`: 核心100行代理实现
   - `InteractiveAgent`: REPL风格交互式代理
   - `TextualAgent`: 富UI交互式代理
   - 协议定义Agent接口契约

2. **模型层** (`src/miniitagent/models/`)
   - `LitellmModel`: 使用LiteLLM的主要模型包装器
   - `AnthropicModel`: 直接Anthropic API集成
   - `PortkeyModel`: Portkey路由和回退支持
   - 模型协议确保跨实现的一致性接口

3. **环境层** (`src/miniitagent/environments/`)
   - `LocalEnvironment`: 在本地shell中执行命令
   - `DockerEnvironment`: 容器化执行
   - `SingularityEnvironment`: Singularity/Apptainer支持
   - 环境协议抽象执行细节

4. **配置系统** (`src/miniitagent/config/`)
   - 基于YAML的配置，使用Jinja2模板
   - 多级配置优先级（CLI > 用户 > 内置 > 环境变量）
   - 常见用例的内置配置（mini.yaml、swebench.yaml等）

5. **入口点** (`src/miniitagent/run/`)
   - `mini.py`: 主CLI入口点，支持双UI模式
   - `github_issue.py`: GitHub问题处理工作流
   - `swebench.py`: 批量SWE-bench评估
   - `inspector.py`: 轨迹浏览器和调试工具

### 关键设计模式

- **基于协议的接口**: 通过Protocols实现鸭子类型和静态类型检查
- **模板驱动配置**: 使用Jinja2模板和环境/模型变量
- **线性消息历史**: 简单的仅追加消息流，便于调试和微调
- **无状态执行**: 每个命令通过subprocess.run独立执行
- **成本和用量跟踪**: 内置模型成本和调用次数计数

### 文件结构概览

```
src/miniitagent/
├── agents/          # 代理实现
├── models/          # 模型集成
├── environments/    # 执行环境
├── config/          # 配置文件和工具
├── run/             # CLI入口点和工作流
├── utils/           # 工具函数（日志、国际化等）
├── packaging/       # 可执行文件打包工具
└── __init__.py      # 核心协议和全局设置
```

## 测试指南

- **单元测试**: 位于 `tests/` 目录，按组件组织
- **测试夹具**: 使用 `conftest.py` 共享测试数据和设置
- **轨迹测试**: 测试数据存储为 `.traj.json` 文件，用于可重现测试
- **环境测试**: 不同执行环境的独立测试套件
- **集成测试**: `tests/run/` 中的CLI命令测试

## 开发工作流

1. **始终使用uv进行依赖管理** - 切勿全局安装
2. **提交前运行pre-commit钩子** - 确保代码质量
3. **为新功能编写测试** - 遵循现有模式
4. **扩展核心组件时使用现有协议**
5. **保持向后兼容性** - 配置和CLI接口
6. **遵循现有架构** - 不要不必要地引入新层级

## 重要注意事项

- 核心哲学是**极简主义** - 除非绝对必要，避免增加复杂性
- **所有模型必须实现Model Protocol** - 确保兼容性
- **所有环境必须实现Environment Protocol** - 确保兼容性
- **配置应是模板驱动的** - 尽可能使用Jinja2
- **错误处理应用户友好** - 提供清晰、可操作的错误消息
- **成本跟踪是强制的** - 所有模型实现都必须实现
- **轨迹保存是自动的** - 所有代理运行都会自动保存轨迹

## 国际化支持

项目支持中文本地化，关键用户界面消息已翻译为中文：
- 系统启动信息
- 交互式提示
- 错误消息
- 帮助文本

使用 `miniitagent.utils.i18n._()` 函数进行字符串本地化。
