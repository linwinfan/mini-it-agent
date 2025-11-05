# Implementation Plan: EXE Packaging Dual Mode Support

**Branch**: `002-exe-packaging` | **Date**: 2025-11-05 | **Spec**: [specs/002-exe-packaging/spec.md](specs/002-exe-packaging/spec.md)
**Input**: Feature specification from `/specs/002-exe-packaging/spec.md`

## Summary

实现EXE打包工具的双模式支持：单EXE文件模式（onefile）和单目录模式（onedir）。当前代码已部分支持onefile参数，但spec文件生成逻辑存在缺陷，需要修复PyInstaller spec文件的语法错误并完善输出路径处理。

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: PyInstaller, typer, rich, litellm
**Storage**: 文件系统（本地磁盘）
**Testing**: pytest
**Target Platform**: Windows (主要), Linux, macOS
**Project Type**: 单项目（命令行工具）
**Performance Goals**: 构建时间<2分钟，单EXE文件大小<200MB
**Constraints**: 保持向后兼容性，默认行为为单EXE模式
**Scale/Scope**: 单个打包工具，支持多种入口点

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **向后兼容性**: 默认行为保持单EXE模式，现有用户不受影响
- [x] **极简主义**: 仅添加必要的配置选项，不增加复杂架构
- [x] **错误处理**: 提供清晰的错误信息和构建结果
- [x] **用户体验**: 支持自定义输出路径和简单命令行参数

## Project Structure

### Documentation (this feature)

```text
specs/002-exe-packaging/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
src/miniitagent/
├── packaging/
│   ├── __init__.py
│   ├── cli.py          # CLI接口，已支持onefile参数
│   └── builder.py      # EXE构建器，需要修复spec文件生成逻辑
└── utils/
    └── log.py          # 日志工具

scripts/
└── build_exe.py        # 主入口点

tests/
└── packaging/          # 打包相关测试（待创建）
```

**Structure Decision**: 保持现有单项目结构，仅修改packaging模块中的builder.py文件以修复spec文件生成逻辑。

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| 无 | - | - |