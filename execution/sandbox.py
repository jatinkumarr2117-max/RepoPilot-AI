

from pathlib import Path
import subprocess
import time


DOCKER_IMAGE = "repopilot-test-runner:local"


def check_repository(repository_path):
    repo = Path(repository_path)

    if repo.exists() and repo.is_dir():
        return "Repository found!"

    return "Repository not found!"


def run_repository_tests(repository_path, timeout_seconds=60):
    repo = Path(repository_path).resolve()

    # Validate repository
    if check_repository(repo) != "Repository found!":
        return {
            "status": "invalid_repository",
            "exit_code": None,
            "stdout": "",
            "stderr": "Repository directory does not exist.",
        }

    tests_dir = repo / "tests"

    if not tests_dir.is_dir():
        return {
            "status": "no_tests",
            "exit_code": None,
            "stdout": "",
            "stderr": "No tests directory found in the repository.",
        }

    # Run tests inside a restricted Docker container
    command = [
        "docker", "run", "--rm",
        "--network", "none",
        "--memory", "256m",
        "--cpus", "1",
        "--pids-limit", "64",
        "--read-only",
        "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m",
        "--security-opt", "no-new-privileges:true",
        "--cap-drop", "ALL",
        "--user", "10001:10001",
        "--mount", f"type=bind,source={repo},target=/workspace,readonly",
        DOCKER_IMAGE,
    ]

    start_time = time.monotonic()

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )

        duration = round(time.monotonic() - start_time, 2)

        return {
            "status": "passed" if result.returncode == 0 else "failed",
            "exit_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "duration_seconds": duration,
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "timeout",
            "exit_code": None,
            "stdout": "",
            "stderr": f"Execution exceeded {timeout_seconds} seconds.",
        }

    except FileNotFoundError:
        return {
            "status": "docker_unavailable",
            "exit_code": None,
            "stdout": "",
            "stderr": "Docker CLI was not found. Install and start Docker Desktop.",
        }

    except OSError as error:
        return {
            "status": "execution_error",
            "exit_code": None,
            "stdout": "",
            "stderr": str(error),
        }


if __name__ == "__main__":
    result = run_repository_tests(".")

    print("\nREPOPILOT EXECUTION REPORT")
    print("--------------------------")
    print("Status:", result["status"])
    print("Exit code:", result["exit_code"])
    print("Duration:", result.get("duration_seconds", "N/A"), "seconds")

    if result["stdout"]:
        print("\nOUTPUT:\n", result["stdout"])

    if result["stderr"]:
        print("\nERRORS:\n", result["stderr"])
