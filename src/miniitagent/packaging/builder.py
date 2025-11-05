"""EXE builder implementation with PyInstaller integration."""

import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple, Dict
from miniitagent.utils.log import logger


@dataclass
class BuildConfiguration:
    """Configuration for EXE building process."""

    entry_point: str
    output_path: Path
    icon_path: Optional[Path] = None
    version: Optional[str] = None
    company_name: Optional[str] = None
    file_description: Optional[str] = None
    optimize_size: bool = False
    onefile: bool = True
    include_data_files: List[Tuple[str, str]] = None
    verbose: bool = False

    def __post_init__(self):
        """Validate configuration after initialization."""
        if self.include_data_files is None:
            self.include_data_files = []

        # Validate entry point
        if self.entry_point not in ENTRY_POINTS:
            raise ValueError(f"Invalid entry point: {self.entry_point}. Must be one of {list(ENTRY_POINTS.keys())}")

        # Validate output path
        if self.onefile and not str(self.output_path).endswith(".exe"):
            raise ValueError("Output path must have .exe extension for onefile mode")

        # Validate icon path if provided
        if self.icon_path and not self.icon_path.suffix.lower() == ".ico":
            raise ValueError("Icon path must be a .ico file")


@dataclass
class PackagingResult:
    """Result of packaging operation."""

    success: bool
    exe_path: Optional[Path] = None
    file_size: Optional[int] = None
    build_time: Optional[float] = None
    errors: List[str] = None
    warnings: List[str] = None

    def __post_init__(self):
        """Initialize default values."""
        if self.errors is None:
            self.errors = []
        if self.warnings is None:
            self.warnings = []


@dataclass
class EntryPointDefinition:
    """Project entry point definition."""

    name: str
    module: str
    function: str
    description: str


# Predefined entry points for the project
ENTRY_POINTS: Dict[str, EntryPointDefinition] = {
    "mini": EntryPointDefinition(
        name="mini",
        module="miniitagent.run.mini",
        function="app",
        description="基本的 REPL 风格界面"
    ),
    "mini-it-agent": EntryPointDefinition(
        name="mini-it-agent",
        module="miniitagent.run.mini",
        function="app",
        description="基本的 REPL 风格界面 (alias)"
    ),
    "mini-extra": EntryPointDefinition(
        name="mini-extra",
        module="miniitagent.run.mini_extra",
        function="main",
        description="Extended functionality"
    ),
    "mini-e": EntryPointDefinition(
        name="mini-e",
        module="miniitagent.run.mini_extra",
        function="main",
        description="Extended functionality (alias)"
    ),
}


class EXEBuilder:
    """Base EXE builder class with PyInstaller integration."""

    def __init__(self, config: BuildConfiguration):
        """Initialize the EXE builder with configuration."""
        self.config = config
        self.project_root = Path(__file__).parent.parent.parent.parent  # Go up to project root

    def build(self) -> PackagingResult:
        """Build EXE file using PyInstaller."""
        import time
        start_time = time.time()

        try:
            # Check if PyInstaller is available
            try:
                import PyInstaller
            except ImportError:
                return PackagingResult(
                    success=False,
                    errors=["PyInstaller is not installed. Run 'pip install pyinstaller' or use 'uv sync --all-extras'"]
                )

            # Check disk space (basic check)
            import shutil
            try:
                total, used, free = shutil.disk_usage(self.project_root)
                if free < 100 * 1024 * 1024:  # Less than 100MB free
                    logger.warning("Low disk space detected. Build may fail.")
            except Exception as e:
                logger.warning(f"Could not check disk space: {e}")

            # Log build start
            logger.info(f"Starting EXE build for entry point: {self.config.entry_point}")
            if self.config.verbose:
                logger.info(f"Build configuration: {self.config}")

            # Create temporary spec file
            spec_file = self._create_spec_file()

            # Build command
            cmd = [sys.executable, "-m", "PyInstaller", str(spec_file)]

            # Add distpath based on output_path
            if self.config.onefile:
                # For onefile mode, output_path should be the full path to the EXE file
                dist_dir = self.config.output_path.parent
                cmd.extend(["--distpath", str(dist_dir)])
            else:
                # For onedir mode, output_path should be the directory path
                dist_dir = self.config.output_path
                cmd.extend(["--distpath", str(dist_dir)])

            if self.config.verbose:
                logger.info(f"Running PyInstaller command: {' '.join(cmd)}")

            # Execute PyInstaller
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)

            build_time = time.time() - start_time

            if result.returncode != 0:
                errors = []
                if result.stderr:
                    errors = [line.strip() for line in result.stderr.split('\n') if line.strip()]
                if not errors:
                    errors = ["PyInstaller build failed with no error output"]

                # Check for common issues
                if "not found" in result.stderr.lower() or "No module named" in result.stderr:
                    errors.append("Missing dependencies detected. Ensure all project dependencies are installed.")

                logger.error(f"Build failed after {build_time:.2f} seconds. Errors: {errors}")
                return PackagingResult(success=False, errors=errors)

            # Get the actual built EXE path
            if self.config.onefile:
                # For onefile mode, the EXE is in the distpath directory with the name from spec
                expected_name = self.config.output_path.stem + ".exe"
                actual_exe_path = self.config.output_path.parent / expected_name
                exe_path = self.config.output_path

                # If the file exists with the expected name, rename it to the desired output path
                if actual_exe_path.exists() and actual_exe_path != exe_path:
                    try:
                        actual_exe_path.rename(exe_path)
                    except Exception as e:
                        logger.warning(f"Could not rename {actual_exe_path} to {exe_path}: {e}")
                        exe_path = actual_exe_path
                elif not actual_exe_path.exists():
                    # Try to find any EXE file in the output directory
                    exe_files = list(self.config.output_path.parent.glob("*.exe"))
                    if exe_files:
                        exe_path = exe_files[0]
                        if exe_path != self.config.output_path:
                            try:
                                exe_path.rename(self.config.output_path)
                                exe_path = self.config.output_path
                            except Exception as e:
                                logger.warning(f"Could not rename {exe_path} to {self.config.output_path}: {e}")
            else:
                # For onedir mode, the output is a directory
                exe_path = self.config.output_path

            # Get file size
            file_size = exe_path.stat().st_size if exe_path.exists() else None

            # Clean up spec file
            if spec_file.exists():
                spec_file.unlink()

            # Clean up build directory (optional)
            build_dir = self.project_root / "build"
            if build_dir.exists() and not self.config.verbose:
                import shutil
                try:
                    shutil.rmtree(build_dir)
                except Exception as e:
                    logger.warning(f"Could not clean up build directory: {e}")

            # Log build completion
            if file_size:
                size_mb = file_size / (1024 * 1024)
                logger.info(f"Build completed successfully in {build_time:.2f} seconds. EXE size: {size_mb:.2f} MB")
            else:
                logger.info(f"Build completed successfully in {build_time:.2f} seconds")

            return PackagingResult(
                success=True,
                exe_path=exe_path,
                file_size=file_size,
                build_time=build_time,
                warnings=[]
            )

        except subprocess.TimeoutExpired:
            build_time = time.time() - start_time
            logger.error(f"Build timed out after {build_time:.2f} seconds")
            return PackagingResult(success=False, errors=["Build timed out. This may indicate insufficient system resources."])
        except PermissionError as e:
            build_time = time.time() - start_time
            logger.error(f"Permission error after {build_time:.2f} seconds: {e}")
            return PackagingResult(success=False, errors=[f"Permission error: {e}. Check file permissions and antivirus settings."])
        except OSError as e:
            build_time = time.time() - start_time
            logger.error(f"OS error after {build_time:.2f} seconds: {e}")
            if "No space left" in str(e) or "disk full" in str(e).lower():
                return PackagingResult(success=False, errors=["Insufficient disk space for build."])
            else:
                return PackagingResult(success=False, errors=[f"OS error: {e}"])
        except Exception as e:
            build_time = time.time() - start_time
            logger.error(f"Build failed after {build_time:.2f} seconds: {e}", exc_info=True)
            return PackagingResult(success=False, errors=[f"Unexpected error: {e}"])

    def _create_spec_file(self) -> Path:
        """Create PyInstaller spec file for the build."""
        entry_point_def = ENTRY_POINTS[self.config.entry_point]

        # Create spec content
        # Pre-calculate paths to avoid self reference in spec file
        # Use forward slashes for paths in spec file (PyInstaller handles this)
        src_path_str = str(self.project_root / "src").replace('\\', '/')
        config_path_str = str(self.project_root / "src" / "miniitagent" / "config").replace('\\', '/')
        locale_path_str = str(self.project_root / "locale").replace('\\', '/')
        tasks_path_str = str(self.project_root / "tasks").replace('\\', '/')

        # Get litellm path for tokenizer files
        import litellm
        litellm_path = str(Path(litellm.__file__).parent / "litellm_core_utils" / "tokenizers").replace('\\', '/')

        # Debug: verify paths exist
        if self.config.verbose:
            logger.info(f"Config path: {config_path_str}")
            logger.info(f"Locale path: {locale_path_str}")
            logger.info(f"Tasks path: {tasks_path_str}")
            logger.info(f"Litellm tokenizer path: {litellm_path}")
            import os
            if os.path.exists(config_path_str):
                logger.info(f"Config files: {os.listdir(config_path_str)}")
            if os.path.exists(locale_path_str):
                logger.info(f"Locale files: {os.listdir(locale_path_str)}")
            if os.path.exists(tasks_path_str):
                logger.info(f"Tasks files: {os.listdir(tasks_path_str)}")
            if os.path.exists(litellm_path):
                logger.info(f"Litellm tokenizer files: {os.listdir(litellm_path)}")

        # Convert module path to absolute file path for PyInstaller
        module_relative_path = entry_point_def.module.replace('.', '/') + '.py'
        module_file_path = str(self.project_root / "src" / module_relative_path).replace('\\', '/')

        # Pre-calculate boolean values for spec file
        onefile_str = str(self.config.onefile)
        if self.config.onefile:
            # For onefile mode, use the output filename without .exe extension
            # Handle relative paths correctly by using os.path.basename
            import os
            output_filename = os.path.basename(str(self.config.output_path))
            if output_filename.endswith('.exe'):
                output_name = output_filename[:-4]
            else:
                output_name = output_filename
        else:
            # For onedir mode, use the output directory name
            import os
            output_name = os.path.basename(str(self.config.output_path))

        spec_content = f"""
# -*- mode: python ; coding: utf-8 -*-

import sys
import os

# Set current working directory to project root for PyInstaller
# Use getattr to safely handle __file__ not being defined
spec_file = getattr(sys.modules[__name__], '__file__', None)
if spec_file is not None:
    project_root = os.path.dirname(os.path.abspath(spec_file))
else:
    # Fallback to current working directory
    project_root = os.getcwd()
sys.path.insert(0, os.path.join(project_root, 'src'))

block_cipher = None

a = Analysis(
    ['{module_file_path}'],
    pathex=['{src_path_str}'],
    binaries=[],
    datas=[
        ('{config_path_str}/*', 'miniitagent/config'),
        ('{config_path_str}/extra/*', 'miniitagent/config/extra'),
        ('{locale_path_str}/*', 'locale'),
        ('{tasks_path_str}/*', 'tasks'),
        ('{litellm_path}/*', 'litellm/litellm_core_utils/tokenizers'),
    ],
    hiddenimports=[
        'miniitagent.run.mini',
        'miniitagent.run.mini_extra',
        'miniitagent.agents.default',
        'miniitagent.agents.interactive',
        'miniitagent.agents.interactive_textual',
        'miniitagent.models.litellm_model',
        'miniitagent.environments.local',
        'miniitagent.utils.i18n',
        'tiktoken',
        'tiktoken.model',
        'tiktoken.registry',
        'tiktoken.core',
        'tiktoken.load',
        'tiktoken_ext',
        'tiktoken_ext.openai_public',
        'chardet',
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

if {onefile_str}:
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.zipfiles,
        a.datas,
        [],
        name='{self.config.entry_point}',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx={'upx' in sys.modules and self.config.optimize_size},
        upx_exclude=[],
        runtime_tmpdir=None,
        console=True,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
"""
        if self.config.icon_path and self.config.icon_path.exists():
            spec_content += f"        icon='{self.config.icon_path}',\n"

        # Add version info if provided
        if self.config.version or self.config.company_name or self.config.file_description:
            spec_content += "        version='''\n"
            if self.config.version:
                spec_content += f"FILEVERSION {self.config.version.replace('.', ',')},0\n"
                spec_content += f"PRODUCTVERSION {self.config.version.replace('.', ',')},0\n"
            else:
                spec_content += "FILEVERSION 1,0,0,0\nPRODUCTVERSION 1,0,0,0\n"

            spec_content += "FILEFLAGSMASK 0x3fL\nFILEFLAGS 0x0L\nFILEOS 0x4L\nFILETYPE 0x1L\nFILESUBTYPE 0x0L\n"

            if self.config.file_description:
                spec_content += f"FILEDESCRIPTION '{self.config.file_description}'\n"
            else:
                spec_content += f"FILEDESCRIPTION '{entry_point_def.description}'\n"

            if self.config.company_name:
                spec_content += f"COMPANYNAME '{self.config.company_name}'\n"
            else:
                spec_content += "COMPANYNAME 'IT-agent'\n"

            spec_content += "'''"

        # Pre-calculate optimize_size for spec file
        optimize_size = self.config.optimize_size

        spec_content += f"""
    )
else:
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name='{output_name}',
        debug=False,
        strip=False,
        upx={'upx' in sys.modules and {optimize_size}},
        upx_exclude=[],
        runtime_tmpdir=None,
        console=True,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
"""

        if self.config.icon_path and self.config.icon_path.exists():
            spec_content += f"        icon='{self.config.icon_path}',\n"

        # Add version info if provided
        if self.config.version or self.config.company_name or self.config.file_description:
            spec_content += "        version='''\n"
            if self.config.version:
                spec_content += f"FILEVERSION {self.config.version.replace('.', ',')},0\n"
                spec_content += f"PRODUCTVERSION {self.config.version.replace('.', ',')},0\n"
            else:
                spec_content += "FILEVERSION 1,0,0,0\nPRODUCTVERSION 1,0,0,0\n"

            spec_content += "FILEFLAGSMASK 0x3fL\nFILEFLAGS 0x0L\nFILEOS 0x4L\nFILETYPE 0x1L\nFILESUBTYPE 0x0L\n"

            if self.config.file_description:
                spec_content += f"FILEDESCRIPTION '{self.config.file_description}'\n"
            else:
                spec_content += f"FILEDESCRIPTION '{entry_point_def.description}'\n"

            if self.config.company_name:
                spec_content += f"COMPANYNAME '{self.config.company_name}'\n"
            else:
                spec_content += "COMPANYNAME 'IT-agent'\n"

            spec_content += "'''\n"

        spec_content += f"""
    )

    coll = COLLECT(
        exe,
        a.binaries,
        a.zipfiles,
        a.datas,
        strip=False,
        upx={'upx' in sys.modules and {optimize_size}},
        upx_exclude=[],
        name='{output_name}',
    )
"""

        # Write spec file
        spec_file = self.project_root / f"{self.config.entry_point}.spec"
        spec_file.write_text(spec_content, encoding='utf-8')
        print(spec_file)
        return spec_file