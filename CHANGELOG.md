<!-- Entries in each category are sorted by merge time, with the latest PRs appearing first. -->

# Changelog

All notable changes to this project will be documented in this file.

The format is based on a mixture of [Keep a Changelog] and [Common Changelog].
This project adheres to [Semantic Versioning], with the exception that minor
releases may include breaking changes.

## [Unreleased]

### Changed

- ⚡ Run `uv sync` once in `minimums` when build isolation is disabled ([#42])
  ([**@denialhaag**])

## [1.1.0] - 2026-12-21

_If you are upgrading, please see [`UPGRADING.md`](UPGRADING.md#110)._

### Added

- ✨ Allow selecting dependency groups in `mqt.nox.tests` via the `groups`
  argument ([#26]) ([**@denialhaag**])

## [1.0.2] - 2026-11-30

### Fixed

- 🐛 Fix `minimums` with colored uv output or an empty build environment ([#10])
  ([**@denialhaag**])

## [1.0.1] - 2026-11-30

### Fixed

- 🐛 Reuse cached editable builds in `minimums` ([#9]) ([**@denialhaag**])

## [1.0.0] - 2026-11-30

### Added

- ✨ Add shared Nox sessions for Python projects ([#1]) ([**@denialhaag**])

<!-- Version links -->

[Unreleased]: https://github.com/munich-quantum-toolkit/nox/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/munich-quantum-toolkit/nox/releases/tag/v1.1.0
[1.0.2]: https://github.com/munich-quantum-toolkit/nox/releases/tag/v1.0.2
[1.0.1]: https://github.com/munich-quantum-toolkit/nox/releases/tag/v1.0.1
[1.0.0]: https://github.com/munich-quantum-toolkit/nox/releases/tag/v1.0.0

<!-- PR links (sorted by PR number in descending order) -->

[#42]: https://github.com/munich-quantum-toolkit/nox/pull/42
[#26]: https://github.com/munich-quantum-toolkit/nox/pull/26
[#10]: https://github.com/munich-quantum-toolkit/nox/pull/10
[#9]: https://github.com/munich-quantum-toolkit/nox/pull/9
[#1]: https://github.com/munich-quantum-toolkit/nox/pull/1

<!-- Contributor -->

[**@denialhaag**]: https://github.com/denialhaag

<!-- General links -->

[Keep a Changelog]: https://keepachangelog.com/en/1.1.0/
[Common Changelog]: https://common-changelog.org
[Semantic Versioning]: https://semver.org/spec/v2.0.0.html
