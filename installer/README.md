# PyInchant Installer

The custom desktop and CLI installer are implemented in
[pyinchant/installer](../pyinchant/installer/README.md).

From the repository root, launch the purple GUI with:

```bash
python -m pyinchant.installer gui
```

CLI preview:

```bash
python -m pyinchant.installer status
python -m pyinchant.installer install .
python -m pyinchant.installer uninstall
```

This first preview installs from a local checkout into the Python interpreter
used to launch it. PyInchant is not published on PyPI yet.
