# Upgrade Guide

This document describes breaking changes and how to upgrade. For a complete list
of changes, including minor and patch releases, please refer to the
[changelog](CHANGELOG.md).

## [Unreleased]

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

[Unreleased]: https://github.com/munich-quantum-toolkit/nox/compare/v1.0.0...HEAD
