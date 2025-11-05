# 全局配置

!!! abstract "配置 mini"

```
* 本指南介绍如何配置 `mini` 智能体的全局设置（如 API 密钥、默认模型等），
  即所有通过环境变量等方式设置的内容。
* 请确保你已熟悉 [快速入门指南](../quickstart.md)。
* 如需了解智能体特定的配置项，请参阅 [YAML 配置文件指南](yaml_configuration.md)。
```

!!! tip "模型设置"

```
模型设置也已在 [快速入门指南](../quickstart.md) 中涵盖。
```

## 设置全局配置

所有全局配置既可以通过环境变量设置，也可以写入 `.env` 文件（运行 `mini` 时会打印该文件的确切路径）。
环境变量的优先级高于 `.env` 文件中的设置。

我们提供了一些辅助命令来更新全局配置。

例如，要设置默认模型和 API 密钥，可以运行：

```bash
mini-extra config setup
```

或更新特定配置项：

```bash
mini-extra config set KEY VALUE
# 例如：
mini-extra config set MITA_MODEL_NAME "openai/Qwen3-Coder"
mini-extra config set MITA_MODEL_API_KEY "sk-..."
```

也可以取消某个配置项：

```bash
mini-extra config unset KEY
# 例如：
mini-extra config unset MITA_MODEL_API_KEY
```

你还可以直接编辑 `.env` 文件，我们为此提供了快捷命令：

```bash
mini-extra config edit
```

如需临时设置环境变量（推荐用于临时实验或 API 密钥）：

```bash
export KEY="value"
# Windows 系统：
setx KEY "value"
```

## 模型与密钥

!!! tip "另请参阅"

```
请先阅读 [快速入门指南](../quickstart.md)——其中已涵盖大部分内容。
```

```bash
# 默认模型名称
#（默认：未设置）
MITA_MODEL_NAME="openai/Qwen3-Coder"

# 默认 API 密钥
#（默认：未设置）
MITA_MODEL_API_KEY="sk-..."
```

如需为 litellm 注册额外的模型（详见 [本地模型文档](../models/local_models.md)），
你可以在智能体代码中指定路径，或者设置以下环境变量：

```bash
LITELLM_MODEL_REGISTRY_PATH="/path/to/your/model/registry.json"
```

全局费用限制：

```bash
# 模型调用次数的全局上限（0 表示无限制）
#（默认：0）
MITA_GLOBAL_CALL_LIMIT="100"

# 全局费用上限（以美元计，0 表示无限制）
#（默认：0）
MITA_GLOBAL_COST_LIMIT="10.00"

# 模型 API 调用失败时的最大重试次数
#（默认：10）
MITA_MODEL_RETRY_STOP_AFTER_ATTEMPT="10"
```

## 默认配置文件路径

```bash
# 除内置配置目录外，额外指定一个智能体的配置文件目录
# 这样就可以通过名称引用自定义配置
MITA_CONFIG_DIR="/path/to/your/own/config/dir"

# mini 运行脚本使用的配置路径
#（默认：package_dir / "config" / "mini.yaml"）
MITA_MINI_CONFIG_PATH="/path/to/your/own/config"

# GitHub issue 脚本使用的配置路径
#（默认：package_dir / "config" / "github_issue.yaml"）
MITA_GITHUB_CONFIG_PATH="/path/to/your/github/config.yaml"

# 轨迹查看器（trajectory inspector）的自定义样式文件路径
#（默认：package_dir / "config" / "mini.tcss"）
MITA_INSPECTOR_STYLE_PATH="/path/to/your/inspector/style.tcss"

# mini 文本界面的自定义样式文件路径
#（默认：package_dir / "config" / "mini.tcss"）
MITA_MINI_STYLE_PATH="/path/to/your/mini/style.tcss"
```

### 环境相关设置

```bash
# Singularity/Apptainer 可执行文件的路径或名称
#（默认："singularity"）
MITA_SINGULARITY_EXECUTABLE="singularity"

# Docker 可执行文件的路径或名称
#（默认："docker"）
MITA_DOCKER_EXECUTABLE="docker"

# Bubblewrap 可执行文件的路径或名称
#（默认："bwrap"）
MITA_BUBBLEWRAP_EXECUTABLE="bwrap"
```

## 默认运行脚本

```bash
# 主命令行工具（CLI）的默认运行脚本入口点
#（默认："miniitagent.run.mini"）
MITA_DEFAULT_RUN="miniitagent.run.mini"

# 设置为 true 时，主 CLI 默认启用可视化模式
#（默认：false）
MITA_VISUAL_MODE_DEFAULT="false"
```

{% include-markdown "_footer.md" %}

