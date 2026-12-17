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
    """Runs all prek hooks and forwards the session arguments."""
    if shutil.which("prek") is None:
        session.install("prek")
    session.run("prek", "run", "--all-files", *session.posargs, external=True)


def tests(
    session: nox.Session,
    *,
    build_isolation: bool = True,
    groups: Sequence[str] = ("test",),
    install_args: Sequence[str] = (),
    pytest_args: Sequence[str] = (),
    extra_deps: Sequence[str] = (),
) -> None:
    """Installs the selected dependency groups and runs pytest.

    Pass ``groups`` to replace the default ``test`` group. Disabling build isolation also installs the ``build`` group.
    The test environment must include ``pytest`` and ``pytest-cov``.

    The session passes ``install_args`` to ``uv sync`` and prepends ``pytest_args`` to ``session.posargs``. It installs
    ``extra_deps`` after synchronization, for example to test an upstream SDK.
    """
    utils.install(session, build_isolation=build_isolation, groups=groups, install_args=install_args)
    utils.run_pytest(session, pytest_args=pytest_args, extra_deps=extra_deps)


def qiskit(
    session: nox.Session,
    *,
    build_isolation: bool = True,
    install_args: Sequence[str] = (),
    pytest_args: Sequence[str] = (),
) -> None:
    """Tests against Qiskit's main branch after installing the locked baseline."""
    tests(
        session,
        build_isolation=build_isolation,
        install_args=install_args,
        pytest_args=pytest_args,
        extra_deps=["qiskit[qasm3-import] @ git+https://github.com/Qiskit/qiskit.git"],
    )


@contextmanager
def _preserve_lockfile(session: nox.Session) -> Generator[None, None, None]:
    """Sets aside and restores the workspace lockfile."""
    workspace = session.run("uv", "--color", "never", "workspace", "dir", silent=True, stderr=None)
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
    """Tests the lowest supported versions of direct dependencies.

    The session sets aside ``uv.lock`` during sync and restores it before running tests. It passes ``install_args`` to
    ``uv sync`` for the current project.

    With ``build_isolation=False``, the session installs the build group and builds the project in its environment.
    """
    sync_args = ["--inexact", "--no-default-groups", "--resolution=lowest-direct", "--group", "test", *install_args]

    with _preserve_lockfile(session):
        if not build_isolation:
            package = nox.project.load_toml()["project"]["name"]
            utils.prepare_build_env(session)
            sync_args = ["--group", "build", *sync_args]
            session.run("uv", "sync", "--no-install-project", *sync_args)
            sync_args = ["--no-build-isolation-package", package, *sync_args]
        session.run("uv", "sync", *sync_args)

    utils.run_pytest(session, pytest_args=["-Wdefault", *pytest_args])
    session.run("uv", "pip", "tree")


def docs(
    session: nox.Session,
    *,
    build_isolation: bool = True,
    install_args: Sequence[str] = (),
    sphinx_args: Sequence[str] = (),
) -> None:
    """Installs the docs group and builds or serves Sphinx documentation."""
    utils.install(session, build_isolation=build_isolation, groups=["docs"], install_args=install_args)
    utils.run_sphinx(session, sphinx_args=sphinx_args)


def stubs(
    session: nox.Session,
    *,
    modules: Sequence[str],
    output_dir: str | Path | None = None,
    stubgen_args: Sequence[str] = (),
) -> None:
    """Generates nanobind stubs and formats them.

    The ``build`` group must include nanobind. ``modules`` contains Python import names such as ``mqt.qmap.sc``. The
    distribution name determines the default output directory. For example, ``mqt-qmap`` uses ``python/mqt/qmap``. The
    session passes extra arguments to ``nanobind.stubgen``.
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
