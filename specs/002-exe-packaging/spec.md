# Feature Specification: EXE Packaging Dual Mode Support

**Feature Branch**: `002-exe-packaging`
**Created**: 2025-11-05
**Status**: Draft
**Input**: User description: "修改创建exe功能，使同时支持单EXE或单目录输出支持"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Build Single EXE File (Priority: P1)

用户需要创建一个独立的EXE文件，包含所有依赖项，便于分发和使用。

**Why this priority**: 这是当前已有的核心功能，必须保持向后兼容性，确保现有用户不受影响。

**Independent Test**: 可以通过运行 `uv run python scripts/build_exe.py --onefile` 命令并验证生成的单个EXE文件是否能正常运行来独立测试。

**Acceptance Scenarios**:

1. **Given** 用户运行构建命令并指定 `--onefile` 或默认行为，**When** 构建完成，**Then** 生成单个EXE文件且能正常启动应用
2. **Given** 用户不指定任何模式参数，**When** 运行构建命令，**Then** 默认生成单个EXE文件（保持向后兼容）

---

### User Story 2 - Build Single Directory Distribution (Priority: P1)

用户需要创建一个包含EXE和相关文件的目录结构，便于调试、更新或减少启动时间。

**Why this priority**: 这是新需求的核心功能，提供更灵活的分发选项，满足不同用户场景需求。

**Independent Test**: 可以通过运行 `uv run python scripts/build_exe.py --onefile=false` 命令并验证生成的目录结构是否包含EXE文件和所有必要依赖来独立测试。

**Acceptance Scenarios**:

1. **Given** 用户运行构建命令并指定 `--onefile=false`，**When** 构建完成，**Then** 生成包含EXE文件和依赖文件的目录结构
2. **Given** 用户需要调试打包问题，**When** 使用单目录模式构建，**Then** 能够查看和修改目录中的文件以进行调试

---

### User Story 3 - Flexible Output Configuration (Priority: P2)

用户希望能够自定义输出路径和文件名，无论使用哪种打包模式。

**Why this priority**: 提供良好的用户体验，允许用户控制输出位置和命名。

**Independent Test**: 可以通过指定不同的 `--output` 参数来测试两种模式下的输出路径配置。

**Acceptance Scenarios**:

1. **Given** 用户指定自定义输出路径，**When** 运行单文件模式构建，**Then** EXE文件生成到指定路径
2. **Given** 用户指定自定义输出路径，**When** 运行单目录模式构建，**Then** 目录结构生成到指定路径

---

### Edge Cases

- 什么情况下磁盘空间不足会影响两种模式的构建？
- 如何处理输出路径已存在的情况？
- 当指定的输出路径没有写权限时，系统应该如何响应？
- 在单目录模式下，如果目录已存在，是覆盖还是合并？

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: 系统必须支持单EXE文件模式（onefile），将所有依赖打包到单个可执行文件中
- **FR-002**: 系统必须支持单目录模式（onedir），将可执行文件和依赖文件分离到目录结构中
- **FR-003**: 单EXE模式必须作为默认行为，保持向后兼容性
- **FR-004**: 用户必须能够通过命令行参数 `--onefile` 或 `--onefile=false` 明确指定打包模式
- **FR-005**: 两种模式都必须支持自定义输出路径和文件名配置
- **FR-006**: 系统必须在构建过程中提供清晰的进度信息和错误报告
- **FR-007**: 两种模式都必须包含所有必要的配置文件、本地化文件和数据文件
- **FR-008**: 构建结果必须包含详细的JSON格式输出，便于脚本自动化处理

### Key Entities

- **BuildConfiguration**: 包含构建参数的配置对象，包括entry_point、output_path、onefile模式标志等
- **PackagingResult**: 构建结果对象，包含成功状态、输出路径、文件大小、构建时间等信息
- **EXEBuilder**: 执行实际构建逻辑的类，负责生成PyInstaller spec文件并调用构建过程

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 用户可以在2分钟内完成任一模式的EXE构建过程（在标准开发机器上）
- **SC-002**: 单EXE模式生成的文件大小不超过200MB（包含所有依赖）
- **SC-003**: 单目录模式生成的目录结构必须包含所有运行时必需的文件，应用启动时间不超过5秒
- **SC-004**: 95%的构建尝试在正确配置的环境下能够成功完成
- **SC-005**: 用户能够通过简单的命令行参数在两种模式间切换，无需修改代码
