# Mini-IT-Agent 架构分析

## 计划项目

- [x] 分析核心架构模式 (Agent, Model, Environment 协议)
- [x] 分析主要入口点和 CLI 结构
- [x] 分析配置系统
- [x] 分析测试结构
- [x] 分析构建和依赖管理

## 架构分析

### 1. 核心架构模式

Mini-SWE-Agent 采用经典的 **Agent-Model-Environment** 三层架构模式，通过 Python Protocol 定义了清晰的接口契约。

```mermaid
flowchart TD
    A[Agent] -->|查询| M[Model]
    A -->|执行| E[Environment]
    M -->|返回响应| A
    E -->|返回观察| A

    subgraph 核心协议
        A["Agent Protocol\n- model: Model\n- env: Environment\n- messages: list\n- run(task): tuple"]
        M["Model Protocol\n- config: Any\n- cost: float\n- n_calls: int\n- query(messages): dict\n- get_template_vars(): dict"]
        E["Environment Protocol\n- config: Any\n- execute(command, cwd): dict\n- get_template_vars(): dict"]
    end
```

**关键特点：**

- **协议驱动**: 通过 `typing.Protocol` 定义接口，支持鸭子类型和静态类型检查
- **松耦合**: Agent 不直接依赖具体 Model 或 Environment 实现
- **可扩展性**: 通过配置和工厂模式支持多种实现

### 2. 主要入口点和 CLI 结构

#### 主入口点

- `src/miniitagent/__main__.py`: 包入口点，调用 `mini` CLI
- `src/miniitagent/run/mini.py`: 主 CLI 应用，提供两种交互模式
  - **REPL 模式**: 简单命令行交互
  - **Textual 模式**: 基于 Textual 的分页式 UI

#### CLI 命令结构

```python
# pyproject.toml 中定义的脚本入口
mini = "miniitagent.run.mini:app"
mini-swe-agent = "miniitagent.run.mini:app"
mini-extra = "miniitagent.run.mini_extra:main"
mini-e = "miniitagent.run.mini_extra:main"
```

#### 执行流程

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Config
    participant ModelFactory
    participant EnvFactory
    participant Agent

    User->>CLI: 运行 mini 命令
    CLI->>Config: 加载配置文件
    CLI->>ModelFactory: 获取模型实例
    CLI->>EnvFactory: 获取环境实例
    CLI->>Agent: 创建代理实例
    Agent->>User: 交互式执行任务
    Agent->>Model: 查询下一步操作
    Agent->>Environment: 执行命令
    Environment-->>Agent: 返回执行结果
    Agent-->>User: 显示结果并继续
```

### 3. 配置系统

#### 配置层次结构

1. **内置配置**: `src/miniitagent/config/` 目录下的 YAML 文件
2. **用户配置**: 通过环境变量 `MITA_CONFIG_DIR` 指定的目录
3. **命令行参数**: 运行时覆盖配置
4. **环境变量**: 全局设置如 `MITA_MODEL_NAME`, `MITA_GLOBAL_COST_LIMIT`

#### 配置加载优先级

```python
# get_config_path 函数的候选路径顺序
candidates = [
    Path(config_spec),                           # 直接指定路径
    Path(os.getenv("MITA_CONFIG_DIR", ".")) / config_spec,  # 用户配置目录
    builtin_config_dir / config_spec,           # 内置配置目录
    builtin_config_dir / "extra" / config_spec, # 内置额外配置
]
```

#### 配置模板系统

使用 Jinja2 模板引擎支持动态配置：

- **系统模板**: 定义 Agent 的系统角色和行为规则
- **实例模板**: 包含具体任务和工作流程指导
- **模板变量**: 自动注入系统信息、环境变量等

### 4. 测试结构

#### 测试目录结构

```
tests/
├── agents/           # Agent 实现测试
├── environments/     # Environment 实现测试
│   └── extra/        # 额外环境测试
├── models/           # Model 实现测试
├── run/              # CLI 和运行时测试
├── config/           # 配置相关测试
└── conftest.py       # pytest 配置
```

#### 测试策略

- **单元测试**: 针对每个核心组件的独立测试
- **集成测试**: CLI 命令和端到端工作流测试
- **环境隔离**: 使用 pytest fixtures 管理测试依赖
- **标记系统**: 使用 `@pytest.mark.slow` 标记慢速测试

### 5. 构建和依赖管理

#### 依赖管理

- **构建系统**: setuptools (pyproject.toml)
- **核心依赖**:
  - `litellm`: 统一的 LLM 接口
  - `typer`: CLI 框架
  - `rich`: 终端富文本输出
  - `textual`: TUI 框架
  - `jinja2`: 模板引擎
- **开发依赖**: pytest, ruff, pre-commit 等

#### 打包和分发

- **Python 包**: 标准 setuptools 打包
- **EXE 打包**: 自定义 EXE 构建工具 (`src/miniitagent/packaging/`)
  - 支持单文件打包
  - 可配置图标、版本信息
  - 基于 pyinstaller 或类似工具

#### 代码质量

- **格式化**: ruff (替代 black + flake8)
- **类型检查**: mypy 兼容
- **预提交钩子**: pre-commit 配置自动格式化和检查

## 架构优势

1. **模块化设计**: 清晰的组件分离，易于扩展和维护
2. **配置驱动**: 灵活的配置系统支持多种使用场景
3. **多环境支持**: 本地、Docker、Singularity 等多种执行环境
4. **多模型支持**: 通过 litellm 支持多种 LLM 提供商
5. **用户友好**: 提供多种交互模式和丰富的错误处理
6. **国际化**: 支持中文等多语言界面

## 潜在改进点

1. **依赖注入**: 可考虑引入依赖注入框架进一步解耦
2. **异步支持**: 当前为同步架构，可考虑异步执行提高性能
3. **插件系统**: 当前通过配置扩展，可考虑更正式的插件架构
4. **监控和日志**: 可增强监控和日志记录能力

## 审查总结

Mini-IT-Agent 展现了一个成熟、模块化的 AI Agent 架构设计。其核心的 Agent-Model-Environment 模式提供了良好的扩展性和维护性。配置系统灵活且层次清晰，测试覆盖全面，构建工具链完整。整体架构遵循了现代 Python 项目的最佳实践，代码质量高，文档完善。

该架构特别适合需要在不同环境（本地、容器化）中运行，并支持多种 LLM 后端的 AI Agent 应用场景。其交互式设计和成本控制机制也体现了对实际使用场景的深入考虑。

