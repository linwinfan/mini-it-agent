import logging
import os
import shlex
import subprocess
import uuid
from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class DockerEnvironmentConfig:
    image: str
    cwd: str = "/"
    """执行命令的工作目录。"""
    env: dict[str, str] = field(default_factory=dict)
    """要在容器中设置的环境变量。"""
    forward_env: list[str] = field(default_factory=list)
    """要从宿主机转发到容器的环境变量。
    仅当宿主机环境中已设置这些变量时才会转发。
    若与 `env` 中定义的变量冲突，则以 `env` 中的值为准。
    """
    timeout: int = 30
    """在容器中执行命令的超时时间（秒）。"""
    executable: str = os.getenv("MITA_DOCKER_EXECUTABLE", "docker")
    """Docker 或容器运行时的可执行文件路径。"""
    run_args: list[str] = field(default_factory=lambda: ["--rm"])
    """传递给 Docker/容器运行时的额外参数。
    默认为 ["--rm"]，表示容器退出后自动删除。
    """
    container_timeout: str = "2h"
    """容器最大运行时长，格式与 `sleep` 命令一致（例如 '2h' 表示 2 小时）。"""
    pull_timeout: int = 120
    """拉取镜像时的超时时间（秒）。"""


class DockerEnvironment:
    def __init__(self, *, config_class: type = DockerEnvironmentConfig, logger: logging.Logger | None = None, **kwargs):
        """该类通过直接调用 Docker 命令在 Docker 容器中执行 Bash 命令。
            有关可用的关键字参数，请参见 `DockerEnvironmentConfig`。
        """
        self.logger = logger or logging.getLogger("minisweagent.environment")
        self.container_id: str | None = None
        self.config = config_class(**kwargs)
        self._start_container()

    def get_template_vars(self) -> dict[str, Any]:
        return asdict(self.config)

    def _start_container(self):
        """Start the Docker container and return the container ID."""
        container_name = f"minisweagent-{uuid.uuid4().hex[:8]}"
        cmd = [
            self.config.executable,
            "run",
            "-d",
            "--name",
            container_name,
            "-w",
            self.config.cwd,
            *self.config.run_args,
            self.config.image,
            "sleep",
            self.config.container_timeout,
        ]
        self.logger.debug(f"正在执行命令启动容器： {shlex.join(cmd)}")
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=self.config.pull_timeout,  # docker pull might take a while
            check=True,
        )
        self.logger.info(f"已启动容器 {container_name}，容器 ID 为 {result.stdout.strip()}")
        self.container_id = result.stdout.strip()

    def execute(self, command: str, cwd: str = "", *, timeout: int | None = None) -> dict[str, Any]:
        """在 Docker 容器中执行命令，并将结果以字典形式返回。"""
        cwd = cwd or self.config.cwd
        assert self.container_id, "容器未启动"

        cmd = [self.config.executable, "exec", "-w", cwd]
        for key in self.config.forward_env:
            if (value := os.getenv(key)) is not None:
                cmd.extend(["-e", f"{key}={value}"])
        for key, value in self.config.env.items():
            cmd.extend(["-e", f"{key}={value}"])
        cmd.extend([self.container_id, "bash", "-lc", command])

        result = subprocess.run(
            cmd,
            text=True,
            timeout=timeout or self.config.timeout,
            encoding="utf-8",
            errors="replace",
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        return {"output": result.stdout, "returncode": result.returncode}

    def cleanup(self):
        """停止并移除 Docker 容器。"""
        if getattr(self, "container_id", None) is not None:  # if init fails early, container_id might not be set
            cmd = f"(timeout 60 {self.config.executable} stop {self.container_id} || {self.config.executable} rm -f {self.container_id}) >/dev/null 2>&1 &"
            subprocess.Popen(cmd, shell=True)

    def __del__(self):
        """Cleanup container when object is destroyed."""
        self.cleanup()
