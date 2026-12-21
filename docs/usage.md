# Using the shared sessions

Keep session names, Python versions, and repository-specific setup in your
`noxfile.py`. The shared functions handle installation and common tasks. Set uv
as the default Nox environment backend as shown below.

## Getting started

Declare the dependencies in `noxfile.py` and call a helper from a regular Nox
session:

```python
# /// script
# dependencies = ["nox>=2026.10.20", "mqt-nox~=1.1.0"]
# ///

import mqt.nox
import nox

nox.options.default_venv_backend = "uv"


@nox.session(python="3.14", reuse_venv=True)
def tests(session: nox.Session) -> None:
    """Run the test suite."""
    mqt.nox.tests(session)
```

Add `mqt-nox~=1.1.0` to your project's development group as well. Run sessions
as usual:

```console
uvx nox -s tests
uvx nox -s tests -- -k some_test
```

Keep `pyproject.toml` alongside `noxfile.py` and update `uv.lock` when
dependencies change. Define a `test` dependency group containing `pytest` and
`pytest-cov` and a `docs` group containing Sphinx and documentation
dependencies.

Build isolation is enabled by default. For projects that build against
dependencies in the session environment, pass `build_isolation=False`, e.g.,
`mqt.nox.tests(session, build_isolation=False)`. This adds the `build` group and
disables isolation for the project package, whose name is read from
`project.name`. Define that group with the project's Python build dependencies.
With isolation disabled, the helpers also check for CMake and Ninja on `PATH`
and install either tool in the session if it is missing.

## Available helpers

| Helper                      | Description                            |
| --------------------------- | -------------------------------------- |
| `mqt.nox.lint(session)`     | Run all prek hooks                     |
| `mqt.nox.tests(session)`    | Run tests                              |
| `mqt.nox.minimums(session)` | Run tests with minimum dependencies    |
| `mqt.nox.qiskit(session)`   | Run tests against Qiskit's main branch |
| `mqt.nox.docs(session)`     | Build or serve documentation           |

The test and documentation helpers accept `build_isolation`.

Tests and docs use the versions in `uv.lock`. The Qiskit helper installs the
upstream version after synchronization. `minimums` sets `uv.lock` aside during
sync and restores it before running tests.

Documentation sessions install the locked docs dependencies and additionally
install sphinx-autobuild for interactive HTML previews. Pass `--non-interactive`
to build only, or `-- -b linkcheck` to check links.

Use `mqt.nox.stubs(session, modules=[...])` to generate nanobind stubs. Stub
generation installs the `build` group, which must include nanobind, and builds
without isolation. Pass full module names such as `mqt.qmap.sc`. The default
output directory follows the MQT layout, e.g., `python/mqt/qmap`. Override it
with `output_dir` if needed.

## Customizing a session

Use `pytest_args` for fixed pytest flags or test paths, `install_args` for
`uv sync` options such as `--all-extras` or `--reinstall-package`, and
`sphinx_args` for Sphinx options. Arguments after `--` are forwarded to the
session's command. `mqt.nox.tests` also accepts `extra_deps` for dependency
overrides installed after synchronization.

`mqt.nox.tests` installs the `test` group by default. Pass `groups` to replace
that selection. For example, a plugin session can use `groups=["test-runner"]`
if that group provides `pytest`, `pytest-cov`, and the plugins it needs. With
`build_isolation=False`, the session still installs the `build` group.

To add a group to the usual test dependencies, include `test` explicitly.

```python
@nox.session(python="3.14", reuse_venv=True)
def evaluation(session: nox.Session) -> None:
    """Run the evaluation tests."""
    mqt.nox.tests(
        session,
        build_isolation=False,
        groups=["test", "evaluation"],
        pytest_args=["eval/ph/tests"],
    )
```

For custom steps between installation and pytest, call `mqt.nox.utils.install`
and `mqt.nox.utils.run_pytest` separately.

Repository-specific build steps and warning filters stay in the local session.
Use `session.env` for environment settings. Maturin and other specialized build
setups should keep their own installation code.
