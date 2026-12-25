"""Evaluate a committed candidate with probes from the evaluator checkout."""

import argparse
import os
import subprocess
import tarfile
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TASKS = ("filter", "budget", "withdraw")


def output(*command: str) -> str:
    return subprocess.check_output(command, text=True).strip()


@contextmanager
def disposable_database() -> Iterator[str]:
    container = output(
        "docker",
        "run",
        "--rm",
        "-d",
        "-p",
        "127.0.0.1::5432",
        "-e",
        "POSTGRES_HOST_AUTH_METHOD=trust",
        "postgres:17-alpine",
    )
    try:
        port = output("docker", "port", container, "5432/tcp").split(":")[-1]
        subprocess.run(
            [
                "docker",
                "exec",
                container,
                "sh",
                "-c",
                "until pg_isready -h 127.0.0.1 -U postgres; do sleep 1; done",
            ],
            check=True,
            timeout=60,
        )
        yield f"postgresql+psycopg://postgres@127.0.0.1:{port}/postgres"
    finally:
        subprocess.run(["docker", "stop", container], check=True)


def evaluate(task: str, revision: str) -> int:
    commit = output(
        "git", "rev-parse", "--verify", "--end-of-options", revision + "^{commit}"
    )
    print(f"Probing {task} at {commit}", flush=True)
    archive = subprocess.check_output(["git", "archive", commit, "backend"])
    with tempfile.TemporaryDirectory() as directory:
        with tarfile.open(fileobj=BytesIO(archive)) as files:
            files.extractall(directory, filter="data")
        backend = Path(directory) / "backend"
        with disposable_database() as database:
            environment = dict(os.environ, DATABASE_URL=database)
            environment.pop("UV_PROJECT_ENVIRONMENT", None)
            environment.pop("VIRTUAL_ENV", None)
            command = ["uv", "run", "--locked"]
            subprocess.run(
                [*command, "alembic", "upgrade", "head"],
                cwd=backend,
                env=environment,
                check=True,
            )
            return subprocess.run(
                [*command, "pytest", "-q", str(ROOT / f"probe_{task}.py")],
                cwd=backend,
                env=environment,
                check=False,
            ).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", choices=TASKS)
    parser.add_argument("--revision", default="HEAD")
    arguments = parser.parse_args()
    if arguments.task:
        return evaluate(arguments.task, arguments.revision)
    for task in TASKS:
        probe = ROOT / f"probe_{task}.py"
        compile(probe.read_bytes(), str(probe), "exec")
        print(f"make evaluate TASK={task} REVISION=HEAD")
    print("See evaluations/README.md for briefs. No candidate executed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
