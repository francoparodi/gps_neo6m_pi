# Changelog

All notable changes to this project are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project adheres to [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-12

### Added
- `gps_neo6m` package with a typed `Fix` dataclass and a reusable
  `parse_fix()` function.
- `GpsReader`, decoupled from pyserial through a minimal `readline()`
  protocol so it can be tested without hardware.
- `gps-neo6m` command (also `python -m gps_neo6m`) with `--port`,
  `--baudrate`, `--json` and `--verbose` options.
- Test suite (pytest) for parsing, reading and the CLI.
- MIT license file and this changelog.
- Tooling: `pyproject.toml`, Ruff (lint and format), pre-commit hooks,
  EditorConfig, GitHub Actions CI and Dependabot.

### Changed
- Coordinates are reported as signed decimal degrees instead of raw
  `ddmm.mmmm` strings plus hemisphere letters.
- GGA sentences from any talker are accepted (`$GPGGA`, `$GNGGA`, ...).
- Default port is `/dev/serial0`, which points to the right UART on every
  Raspberry Pi model.
- README updated for current Raspberry Pi OS (`raspi-config`,
  `dtoverlay=disable-bt`).

### Fixed
- The serial port was reopened on every loop iteration, losing data.
- Sentences with an invalid checksum or malformed fields crashed the script.
- The built-in `time` module was shadowed by a local variable.

### Removed
- `start_gps.py`, replaced by the `gps-neo6m` command.

## [0.1.0] - 2020-05-23

### Added
- First version: script printing GGA data read from the NEO-6M.

[1.0.0]: https://github.com/francoparodi/gps_neo6m_pi/compare/v0.1.0...v1.0.0
[0.1.0]: https://github.com/francoparodi/gps_neo6m_pi/releases/tag/v0.1.0
