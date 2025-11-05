# Quick Start: EXE Packaging Dual Mode

## Installation

确保已安装所有依赖项：

```bash
# 安装开发模式（包含所有依赖）
uv pip install -e .[dev]

# 或仅安装运行时依赖（包含PyInstaller）
uv pip install -e .
```

## Basic Usage

### Single EXE Mode (Default)

```bash
# 使用默认设置构建单个EXE文件
uv run python scripts/build_exe.py

# 指定自定义输出路径
uv run python scripts/build_exe.py --output ./dist/my-app.exe

# 启用大小优化
uv run python scripts/build_exe.py --optimize
```

### Single Directory Mode

```bash
# 构建目录模式（包含EXE和依赖文件）
uv run python scripts/build_exe.py --onefile=false

# 指定自定义输出目录
uv run python scripts/build_exe.py --onefile=false --output ./dist/my-app-dir

# 使用自定义图标
uv run python scripts/build_exe.py --onefile=false --icon ./app.ico
```

## Entry Points

支持多种入口点：

```bash
# 基本REPL界面（默认）
uv run python scripts/build_exe.py --entry-point mini

# 扩展功能
uv run python scripts/build_exe.py --entry-point mini-extra

# 别名支持
uv run python scripts/build_exe.py --entry-point mini-it-agent
uv run python scripts/build_exe.py --entry-point mini-e
```

## Advanced Options

```bash
# 设置版本信息
uv run python scripts/build_exe.py --version "1.2.3"

# 设置公司名称
uv run python scripts/build_exe.py --company "My Company"

# 设置文件描述
uv run python scripts/build_exe.py --description "My awesome app"

# 详细输出（用于调试）
uv run python scripts/build_exe.py --verbose
```

## Expected Output

成功构建后，您将看到类似以下的输出：

```json
{
  "success": true,
  "exe_path": "./mini-it-agent.exe",
  "file_size": 157286400,
  "build_time": 45.23,
  "errors": [],
  "warnings": []
}
```

失败时会显示详细的错误信息：

```json
{
  "success": false,
  "exe_path": null,
  "file_size": null,
  "build_time": 12.5,
  "errors": [
    "Insufficient disk space for build.",
    "Permission error: [Errno 13] Permission denied"
  ],
  "warnings": []
}
```

## Troubleshooting

### Common Issues

1. **PyInstaller not installed**: 运行 `uv sync --all-extras` 安装所有依赖
2. **Missing dependencies**: 确保所有项目依赖已安装
3. **Disk space insufficient**: 确保有至少100MB可用空间
4. **Permission errors**: 检查输出目录的写权限

### Debugging Tips

- 使用 `--verbose` 参数获取详细构建日志
- 检查生成的spec文件（临时文件，构建后删除）
- 在构建前验证输出路径是否存在和权限