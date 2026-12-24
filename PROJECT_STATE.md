# PyInchant Project State

Last updated: 2026-12-24

## Identity

- Name: PyInchant
- Repository: https://github.com/smm2318/PyInchant
- Default branch: main
- Visibility: Public
- Project model: Hybrid framework + runtime
- Source format: Extended Python using .pyi
- Platforms: Windows, Linux, macOS
- Installer direction: CLI + GUI
- Package ecosystem: pip / PyPI compatible

## Non-negotiable design principles

- Keep syntax close to ordinary Python.
- Make PyInchant built-ins available in its runtime without repetitive imports.
- Load heavyweight capabilities only when needed.
- Preserve Python and pip interoperability.
- Do not advertise planned engines as implemented.
- Work directly on main; do not introduce extra branches or pull-request workflows.

## Planned capability engines

1. Advanced Math
2. Performance
3. Universal Development (websites, apps, language interoperability, build)
4. AI
5. Database, Deploy & GitHub
6. Network
7. Security
8. Testing
9. Debugging
10. UI
11. File
12. Automation
13. Data
14. Plugins
15. Logging & Monitoring
16. Web & Data Formats (JSON, optional .pjson, HTML, CSS)

## Milestones

- M0 — Project Foundation: in progress
- M1 — Installer: not started
- M2 — Core & Runtime: not started
- M3 — Compiler: not started
- M4 — Package System: not started
- M5 — Extended Python and capability engines: not started
- M6 — Release 1.0: not started

## Implemented in M0

- Python package metadata in pyproject.toml
- Package skeleton for core, runtime, compiler, and engines
- CLI commands: --version, doctor, new, run
- Python-compatible .pyi bootstrap runner
- Starter project generation
- Initial tests for package, CLI, source execution, and project creation
- GitHub Actions test matrix for Python 3.11–3.13 on Ubuntu, Windows, and macOS
- Architecture, capability, roadmap, and contribution documentation

## Important limitations

- The .pyi runner currently accepts Python-compatible syntax only.
- The extended-language compiler does not exist yet.
- The 16 capability engines are planned; they are not implemented yet.
- CI has been configured, but its first completed run still needs verification.

## Next steps

1. Verify the first GitHub Actions run and fix any failures.
2. Complete M0 with cross-platform quality checks and repository structure review.
3. Start M1 by designing the installer architecture and installation lifecycle.
4. Implement runtime built-ins in M2 before adding extended syntax in M3.
