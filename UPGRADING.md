# Upgrade Guide

This document describes breaking changes and how to upgrade. For a complete list
of changes, including minor and patch releases, please refer to the
[changelog](CHANGELOG.md).

## [Unreleased]

### Minimum dependencies without build isolation

`mqt.nox.minimums(session, build_isolation=False)` now installs dependencies and
builds the project in a single `uv sync`. In a fresh environment, resolution can
fail if uv needs the build backend to determine the project version or
dependencies.

If your project relies on the backend for this metadata, use
`mqt.nox.minimums(session)` to enable build isolation or declare the metadata
statically in `pyproject.toml`.

## [1.1.0]

### Selecting dependency groups for test sessions

`mqt.nox.tests` now accepts a `groups` argument to select which dependency
groups to install. Existing sessions continue to install the `test` group by
default.

Sessions that call `utils.install` and `utils.run_pytest` separately to select
dependency groups can now use a single call to `mqt.nox.tests`.

```python
mqt.nox.tests(session, groups=["test-runner"], pytest_args=["tests/plugins"])
```

<!-- Version links -->

[Unreleased]: https://github.com/munich-quantum-toolkit/nox/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/munich-quantum-toolkit/nox/compare/v1.0.2...v1.1.0
