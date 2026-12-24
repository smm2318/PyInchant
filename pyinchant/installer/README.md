# PyInchant Installer

The first installer preview provides a custom purple desktop interface and a
cross-platform command-line interface. It installs from a local source checkout
because PyInchant is not yet published on PyPI.

## Graphical installer

From the repository root:

```bash
python -m pyinchant.installer gui
```

The GUI lets you choose the repository folder, install PyInchant into the
currently selected Python interpreter, inspect installation status, and
uninstall it. It uses Tkinter from the Python standard library.

## Command line

```bash
python -m pyinchant.installer status
python -m pyinchant.installer install .
python -m pyinchant.installer install . --user
python -m pyinchant.installer uninstall
```

After installing the package, the same commands are available through
`pyinchant-installer`.

## Notes

- Installation targets the Python interpreter used to launch the installer.
- A local source folder must contain `pyproject.toml` and the `pyinchant/`
  package directory.
- The C++ extension is optional at package-build time; a compiler toolchain may
  be required to build it. Python fallback behavior remains available.
- This is an early installer preview, not a signed production installer or a
  packaged native executable.
