# Copyright (c) 2026 Munich Quantum Software Company GmbH
# All rights reserved.
#
# SPDX-License-Identifier: Apache-2.0
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Sessions for Python projects using uv dependency groups."""

from __future__ import annotations

import shutil
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

import nox
from mqt.nox import utils

if TYPE_CHECKING:
    from collections.abc import Generator, Sequence


def lint(session: nox.Session) -> None:
    """Run all prek hooks, forwarding the session arguments."""
    if shutil.which("prek") is None:
        session.install("prek")
    session.run("prek", "run", "--all-files", *session.posargs, external=True)


def tests(
    session: nox.Session,
    *,
    build_isolation: bool = True,
    install_args: Sequence[str] = (),
    pytest_args: Sequence[str] = (),
    extra_deps: Sequence[str] = (),
) -> None:
    """Install the test group and run ``pytest`` with optional dependency overrides.

    ``install_args`` go to uv sync. ``pytest_args`` precede session.posargs. ``extra_deps`` are installed after
    synchronization, e.g., an upstream SDK. The test group must include ``pytest-cov`` for coverage.
    """
    utils.install(session, build_isolation=build_isolation, groups=["test"], install_args=install_args)
    utils.run_pytest(session, pytest_args=pytest_args, extra_deps=extra_deps)


def qiskit(
    session: nox.Session,
    *,
    build_isolation: bool = True,
    install_args: Sequence[str] = (),
    pytest_args: Sequence[str] = (),
) -> None:
    """Test against Qiskit's main branch after installing the locked baseline."""
    tests(
        session,
        build_isolation=build_isolation,
        install_args=install_args,
        pytest_args=pytest_args,
        extra_deps=["qiskit[qasm3-import] @ git+https://github.com/Qiskit/qiskit.git"],
    )


@contextmanager
def _preserve_lockfile(session: nox.Session) -> Generator[None, None, None]:
    """Set aside and restore the workspace lockfile."""
    workspace = session.run("uv", "workspace", "dir", silent=True, stderr=None)
    if not workspace:
        session.error("Could not locate the uv workspace")
    lockfile = Path(workspace.rstrip("\r\n")) / "uv.lock"
    backup_dir = lockfile.with_name(".nox-uv-lock")
    try:
        backup_dir.mkdir()
    except FileExistsError:
        session.error(f"Lockfile backup directory {backup_dir} already exists. Check for an active session or backup.")

    backup = backup_dir / lockfile.name
    had_lockfile = lockfile.exists() or lockfile.is_symlink()
    try:
        if had_lockfile:
            lockfile.replace(backup)
        yield
    finally:
        if backup.exists() or backup.is_symlink():
            backup.replace(lockfile)
        elif not had_lockfile:
            lockfile.unlink(missing_ok=True)
        backup_dir.rmdir()


def minimums(
    session: nox.Session,
    *,
    build_isolation: bool = True,
    install_args: Sequence[str] = (),
    pytest_args: Sequence[str] = (),
) -> None:
    """Test the lowest supported versions of direct dependencies.

    With ``build_isolation=False``, install the build group and build in the session environment.
    Set aside ``uv.lock`` during sync and restore it before running tests. Run this session sequentially.
    ``install_args`` are passed to uv sync for the current project.
    """
    if any(arg.split("=", 1)[0] in {"--directory", "--project", "--script"} for arg in install_args):
        session.error("The minimums session uses the current project. Use session.chdir() to select another project.")

    sync_args = ["--group", "test", *install_args]
    if not build_isolation:
        package = nox.project.load_toml()["project"]["name"]
        utils.prepare_build_env(session)
        sync_args = ["--group", "build", "--no-build-isolation-package", package, *sync_args]

    with _preserve_lockfile(session):
        session.run("uv", "sync", "--inexact", "--no-default-groups", "--resolution=lowest-direct", *sync_args)
    utils.run_pytest(session, pytest_args=["-Wdefault", *pytest_args])
    session.run("uv", "pip", "tree")


def docs(
    session: nox.Session,
    *,
    build_isolation: bool = True,
    install_args: Sequence[str] = (),
    sphinx_args: Sequence[str] = (),
) -> None:
    """Install the docs group and build or serve Sphinx documentation."""
    utils.install(session, build_isolation=build_isolation, groups=["docs"], install_args=install_args)
    utils.run_sphinx(session, sphinx_args=sphinx_args)


def stubs(
    session: nox.Session,
    *,
    modules: Sequence[str],
    output_dir: str | Path | None = None,
    stubgen_args: Sequence[str] = (),
) -> None:
    """Generate nanobind stubs and format them.

    The ``build`` group must include nanobind. ``modules`` contains Python import names, e.g., ``mqt.qmap.sc``.
    MQT distribution names such as ``mqt-qmap`` determine the default output directory, e.g., ``python/mqt/qmap``.
    Extra arguments go to nanobind.stubgen.
    """
    if not modules:
        session.error("At least one nanobind module is required")
    package = nox.project.load_toml()["project"]["name"]
    module_prefix = package.replace("-", ".")
    utils.install(session, build_isolation=False)
    output_dir = Path(output_dir) if output_dir is not None else Path("python", *module_prefix.split("."))
    session.run(
        "python",
        "-m",
        "nanobind.stubgen",
        "--recursive",
        "--include-private",
        "--output-dir",
        output_dir,
        *(arg for module in modules for arg in ["--module", module]),
        *stubgen_args,
        *session.posargs,
    )
    utils.format_stubs(session, sorted(output_dir.rglob("*.pyi")))
