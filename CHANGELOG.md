# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.5.1] - 2026-12-17

### Added
- Python package on PyPI: `pip install liquidglass`. The Windows wheel (`win_amd64`) ships `lgwin.dll`; the pure wheel uses the OpenGL backend on Linux and macOS.
- `liquidglass` import package (`attach`, `Glass`, `native_available`) on top of the existing `liquidglass_qt` and `liquidglass_win` modules.
- Native Windows: `lg_set_edgelit` (off by default) lets the content layer light the glass from inside.
- `python/glass_window.py`: puts glass behind a Windows Terminal window.
- CI builds and import-tests both Python wheels on Windows; tagged releases publish to PyPI and npm.

### Fixed
- Nested shapes (a button inside a card): the smaller shape's material and tint are used (GLSL shader, web and Qt).

### Web 0.5.0
- npm `@dilmurod3037729/liquidglass-web@0.5.0`: TypeScript declarations (`index.d.ts`), English docs, demo and error messages, the nested-shape shader fix.

## [0.5.0] - 2026-11-09

### Added
- CI: web tests, core on Linux, Windows and macOS, Windows DLL build. `build_dll.bat` finds any installed Visual Studio.
- Release workflow that attaches a prebuilt `lgwin.dll` to a tagged release.
- Native Windows: `lg_set_content_rect` uploads only the changed rectangle of the content layer (a blinking cursor no longer re-uploads the window).
- Native Windows: `lg_beat` render-thread heartbeat for host watchdogs.

### Changed
- Native Windows: redraws caused by a changing backdrop are rate-limited per window, so several glass windows over a 60 Hz backdrop no longer saturate the GPU (92 % busy in the worst measured case before).
- Native Windows: the glass follows a topmost target window.

### Fixed
- Native Windows: transient errors (RDP session, locked screen) are retried instead of leaving the overlay permanently broken.

## [0.4.1] - web

- Per-shape material, transparent overlay mode, shader fixes.

## [0.4.0]

- Native Windows backend (`lgwin.dll`), Qt 6 backend, per-shape materials, popups, tuner.

[Unreleased]: https://github.com/dilmurod3037729-max/liquidglass/compare/v0.5.1...HEAD
[0.5.1]: https://github.com/dilmurod3037729-max/liquidglass/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/dilmurod3037729-max/liquidglass/compare/v0.4.0...v0.5.0
