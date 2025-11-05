# Data Model: EXE Packaging Configuration

## BuildConfiguration

```python
@dataclass
class BuildConfiguration:
    """Configuration for EXE building process."""

    entry_point: str                    # 入口点名称 (mini, mini-it-agent, mini-extra, mini-e)
    output_path: Path                   # 输出路径（文件或目录，取决于onefile模式）
    icon_path: Optional[Path] = None    # 图标文件路径 (.ico)
    version: Optional[str] = None       # 版本信息
    company_name: Optional[str] = None  # 公司/作者名称
    file_description: Optional[str] = None  # 文件描述
    optimize_size: bool = False         # 是否启用大小优化
    onefile: bool = True                # 是否使用单文件模式
    include_data_files: List[Tuple[str, str]] = None  # 额外数据文件
    verbose: bool = False               # 详细输出
```

## PackagingResult

```python
@dataclass
class PackagingResult:
    """Result of packaging operation."""

    success: bool                       # 构建是否成功
    exe_path: Optional[Path] = None     # EXE文件路径（onefile模式）或目录路径（onedir模式）
    file_size: Optional[int] = None     # 文件大小（bytes）
    build_time: Optional[float] = None  # 构建时间（seconds）
    errors: List[str] = None            # 错误列表
    warnings: List[str] = None          # 警告列表
```

## EntryPointDefinition

```python
@dataclass
class EntryPointDefinition:
    """Project entry point definition."""

    name: str           # 入口点名称
    module: str         # 模块路径
    function: str       # 函数名称
    description: str    # 描述
```

## Validation Rules

### BuildConfiguration Validation
- `entry_point` 必须是预定义的入口点之一：["mini", "mini-it-agent", "mini-extra", "mini-e"]
- `output_path` 在onefile模式下必须以.exe结尾
- `output_path` 在onedir模式下可以是任意目录路径
- `icon_path` 如果提供，必须是.ico文件
- `include_data_files` 默认为空列表

### PackagingResult Validation
- `success` 为True时，`exe_path` 必须存在
- `file_size` 仅在文件存在时设置
- `errors` 和 `warnings` 默认为空列表

## State Transitions

1. **Initialized** → **Building**: 配置验证通过，开始构建
2. **Building** → **Success**: 构建完成，结果成功
3. **Building** → **Failed**: 构建失败，记录错误
4. **Success/Failed** → **Cleanup**: 清理临时文件（可选）