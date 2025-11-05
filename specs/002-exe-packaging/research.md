# Research: EXE Packaging Dual Mode Support

## Decision: 修复PyInstaller spec文件生成逻辑

### Rationale
当前代码中的spec文件生成逻辑存在语法错误。在目录模式（onedir）下，COLLECT部分的语法不正确，缺少EXE定义。正确的PyInstaller spec文件应该在onedir模式下先定义EXE，然后在COLLECT中包含它。

### Alternatives considered
1. **完全重写spec文件生成**: 过于复杂，不必要
2. **使用PyInstaller API直接调用**: 可能不稳定，且失去spec文件的灵活性
3. **修复现有逻辑**: 最简单且保持向后兼容

选择方案3，因为它最小化改动且解决问题。

## Decision: 输出路径处理改进

### Rationale
当前代码假设输出路径总是.exe文件，但在目录模式下，输出应该是一个目录。需要根据onefile参数动态处理输出路径。

### Alternatives considered
1. **强制用户指定目录路径**: 用户体验差
2. **自动推断输出路径**: 基于onefile参数自动处理，用户体验好
3. **添加单独的输出目录参数**: 增加复杂性

选择方案2，自动根据onefile参数处理输出路径。

## Decision: 错误处理和验证

### Rationale
需要添加更完善的错误处理，特别是针对磁盘空间不足、权限问题和输出路径冲突的情况。

### Alternatives considered
1. **依赖PyInstaller的错误处理**: 不够详细
2. **添加预检查**: 在构建前验证条件，提供更好的用户体验
3. **后处理错误分析**: 构建失败后分析原因

选择方案2+3的组合，既在构建前进行预检查，也在构建失败后提供详细错误分析。