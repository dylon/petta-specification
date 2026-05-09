#!/usr/bin/env python3
"""Create the PeTTa-owned Python environment used by wrapper observations."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PETTA = (ROOT / "../PeTTa").resolve()
PETTA_PYTHON = PETTA / "python"
DEFAULT_VENV = PETTA / "venv"


def bin_path(venv_dir: Path, name: str) -> Path:
    scripts = "Scripts" if os.name == "nt" else "bin"
    exe = f"{name}.exe" if os.name == "nt" else name
    return venv_dir / scripts / exe


def run(
    cmd: list[str],
    *,
    cwd: Path = ROOT,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, env=env, text=True, capture_output=True, check=False)


def require_command(name: str) -> None:
    if shutil.which(name) is None:
        raise SystemExit(f"missing required command `{name}`")


def runtime_variables() -> dict[str, str]:
    require_command("swipl")
    proc = run(["swipl", "--dump-runtime-variables"])
    if proc.returncode != 0:
        raise SystemExit(f"failed to inspect SWI-Prolog runtime:\n{proc.stderr}")
    values: dict[str, str] = {}
    for line in proc.stdout.splitlines():
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key] = value.strip().strip('";')
    for key in ("PLBASE", "PLLIBDIR", "PLLIBSWIPL", "PLTHREADS"):
        if key not in values:
            raise SystemExit(f"`swipl --dump-runtime-variables` did not report {key}")
    if values["PLTHREADS"] != "yes":
        raise SystemExit("the active SWI-Prolog build does not support threads")
    return values


def create_venv(venv_dir: Path, clear: bool) -> Path:
    venv.EnvBuilder(with_pip=True, clear=clear).create(venv_dir)
    python = bin_path(venv_dir, "python")
    if not python.exists():
        raise SystemExit(f"venv python was not created at {python}")
    return python


def export_uv_requirements() -> str:
    proc = run(
        [
            "uv",
            "export",
            "--project",
            str(PETTA_PYTHON),
            "--frozen",
            "--no-emit-project",
            "--no-dev",
            "--format",
            "requirements.txt",
            "--no-hashes",
            "--no-header",
        ]
    )
    if proc.returncode != 0:
        raise SystemExit(
            "failed to export dependencies from ../PeTTa/python/uv.lock with uv. "
            "Use --no-uv to fall back to pyproject.toml dependency ranges.\n"
            f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        )
    return proc.stdout


def pyproject_dependencies() -> list[str]:
    pyproject = PETTA_PYTHON / "pyproject.toml"
    if not pyproject.exists():
        raise SystemExit(f"missing PeTTa Python metadata: {pyproject}")
    data = tomllib.loads(pyproject.read_text())
    deps = data.get("project", {}).get("dependencies", [])
    if not isinstance(deps, list) or not all(isinstance(dep, str) for dep in deps):
        raise SystemExit(f"invalid [project].dependencies in {pyproject}")
    return deps


def install_dependencies(python: Path, use_uv: bool) -> None:
    if use_uv and shutil.which("uv") and (PETTA_PYTHON / "uv.lock").exists():
        requirements = export_uv_requirements()
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as handle:
            handle.write(requirements)
            req_path = Path(handle.name)
        try:
            proc = run([str(python), "-m", "pip", "install", "-r", str(req_path)])
        finally:
            req_path.unlink(missing_ok=True)
    else:
        deps = pyproject_dependencies()
        if not deps:
            raise SystemExit(f"no dependencies found in {PETTA_PYTHON / 'pyproject.toml'}")
        proc = run([str(python), "-m", "pip", "install", *deps])
    if proc.returncode != 0:
        raise SystemExit(
            "failed to install PeTTa Python dependencies. Ensure network access, "
            "compiler/Python/SWI development headers, and Python build tooling are available.\n"
            f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        )


def verify_environment(python: Path) -> None:
    code = (
        "import sys; "
        f"sys.path.insert(0, {str(PETTA_PYTHON)!r}); "
        "import janus_swi as janus; "
        "r = janus.query_once('true'); "
        "assert r and r.get('truth') is True, r; "
        "import petta; "
        "assert hasattr(petta, 'PeTTa'); "
        "print('PeTTa Python environment ok')"
    )
    proc = run([str(python), "-c", code])
    if proc.returncode != 0:
        raise SystemExit(
            "PeTTa Python environment failed runtime verification.\n"
            f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        )
    print(proc.stdout.strip())


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--venv", default=str(DEFAULT_VENV), help="venv directory, default ../PeTTa/venv")
    parser.add_argument("--recreate", action="store_true", help="recreate the venv from scratch")
    parser.add_argument("--skip-install", action="store_true", help="only verify an existing venv")
    parser.add_argument("--no-uv", action="store_true", help="install dependency ranges from pyproject.toml instead of uv.lock")
    args = parser.parse_args()

    if not PETTA_PYTHON.exists():
        raise SystemExit(f"missing PeTTa Python source directory: {PETTA_PYTHON}")
    runtime_variables()

    venv_dir = Path(args.venv)
    if not venv_dir.is_absolute():
        venv_dir = (ROOT / venv_dir).resolve()

    if args.skip_install:
        python = bin_path(venv_dir, "python")
        if not python.exists():
            raise SystemExit(f"no existing venv python at {python}")
    else:
        python = create_venv(venv_dir, args.recreate)
        install_dependencies(python, use_uv=not args.no_uv)

    verify_environment(python)
    print(f"PeTTa Python venv ready: {venv_dir}")
    print(
        "Use: "
        f"{python} verification/run_json_observations.py "
        "--conformance-dir conformance "
        "--features prolog-ffi,python-ffi,static-import,git-import"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
