"""Custom Tkinter desktop installer for PyInchant."""

from __future__ import annotations

from pathlib import Path
import queue
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from pyinchant import __version__
from pyinchant.installer.core import install_from_source, installation_status, uninstall


PURPLE = "#8054E8"
PURPLE_DARK = "#6036C7"
INK = "#201A2B"
MUTED = "#827B8D"
PANEL = "#FFFFFF"
CANVAS = "#F5F2FA"
BORDER = "#E8E2F0"


class PyInchantInstaller:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("PyInchant Setup")
        self.root.geometry("760x570")
        self.root.minsize(700, 530)
        self.root.configure(bg=CANVAS)
        self.root.resizable(True, True)

        self.source = tk.StringVar(value=str(Path(__file__).resolve().parents[2]))
        self.status_text = tk.StringVar(value="Ready to install")
        self.detail_text = tk.StringVar(value="Choose a source folder to begin.")
        self.events: queue.Queue[tuple[str, object]] = queue.Queue()
        self.busy = False

        self._configure_style()
        self._build()
        self._refresh_status()
        self.root.after(120, self._poll_events)

    def _configure_style(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Py.Horizontal.TProgressbar",
            troughcolor="#EAE4F3",
            background=PURPLE,
            bordercolor="#EAE4F3",
            lightcolor=PURPLE,
            darkcolor=PURPLE,
        )
        style.configure(
            "Py.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=(16, 10),
            background=PURPLE,
            foreground="#FFFFFF",
            borderwidth=0,
        )
        style.map("Py.TButton", background=[("active", PURPLE_DARK), ("disabled", "#BEB2D5")])
        style.configure(
            "Secondary.TButton",
            font=("Segoe UI", 10),
            padding=(14, 9),
            background="#F0EBF8",
            foreground=INK,
            borderwidth=0,
        )
        style.map("Secondary.TButton", background=[("active", "#E5DCF3")])

    def _build(self) -> None:
        header = tk.Frame(self.root, bg=INK, height=142)
        header.pack(fill="x")
        header.pack_propagate(False)

        brand = tk.Frame(header, bg=INK)
        brand.pack(fill="both", expand=True, padx=34, pady=23)
        mark = tk.Canvas(brand, width=54, height=54, bg=INK, highlightthickness=0)
        mark.pack(side="left", padx=(0, 16))
        mark.create_oval(2, 2, 52, 52, fill=PURPLE, outline="")
        mark.create_text(27, 27, text="P", fill="white", font=("Segoe UI", 26, "bold"))
        title_area = tk.Frame(brand, bg=INK)
        title_area.pack(side="left", fill="y")
        tk.Label(
            title_area, text="PyInchant", bg=INK, fg="white",
            font=("Segoe UI", 23, "bold")
        ).pack(anchor="w")
        tk.Label(
            title_area, text="PYTHON SIMPLICITY. PYINCHANT POWER.",
            bg=INK, fg="#BFB2D8", font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", pady=(2, 0))
        tk.Label(
            brand, text=f"SETUP  •  {__version__}", bg=INK, fg="#CFC5DF",
            font=("Segoe UI", 9)
        ).pack(side="right", anchor="s", pady=6)

        body = tk.Frame(self.root, bg=CANVAS)
        body.pack(fill="both", expand=True, padx=30, pady=23)

        card = tk.Frame(body, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        card.pack(fill="both", expand=True)
        content = tk.Frame(card, bg=PANEL)
        content.pack(fill="both", expand=True, padx=25, pady=22)

        tk.Label(
            content, text="Install PyInchant", bg=PANEL, fg=INK,
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w")
        tk.Label(
            content,
            text="Install the framework into the Python interpreter running this setup.",
            bg=PANEL, fg=MUTED, font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(5, 20))

        tk.Label(
            content, text="SOURCE FOLDER", bg=PANEL, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w")
        source_row = tk.Frame(content, bg=PANEL)
        source_row.pack(fill="x", pady=(7, 18))
        self.source_entry = tk.Entry(
            source_row, textvariable=self.source, relief="flat",
            bg="#F7F5FA", fg=INK, insertbackground=INK,
            font=("Segoe UI", 9), highlightthickness=1,
            highlightbackground=BORDER, highlightcolor=PURPLE
        )
        self.source_entry.pack(side="left", fill="x", expand=True, ipady=11, padx=(0, 9))
        ttk.Button(
            source_row, text="Browse", style="Secondary.TButton",
            command=self._browse
        ).pack(side="right")

        info = tk.Frame(content, bg="#F8F5FC", highlightbackground="#EEE8F6", highlightthickness=1)
        info.pack(fill="x", pady=(0, 18))
        self.status_label = tk.Label(
            info, textvariable=self.status_text, bg="#F8F5FC", fg=PURPLE_DARK,
            font=("Segoe UI", 11, "bold")
        )
        self.status_label.pack(anchor="w", padx=14, pady=(12, 3))
        tk.Label(
            info, textvariable=self.detail_text, bg="#F8F5FC", fg=MUTED,
            font=("Segoe UI", 9), wraplength=600, justify="left"
        ).pack(anchor="w", padx=14, pady=(0, 12))

        self.progress = ttk.Progressbar(
            content, style="Py.Horizontal.TProgressbar", mode="indeterminate"
        )
        self.progress.pack(fill="x", pady=(0, 17))

        actions = tk.Frame(content, bg=PANEL)
        actions.pack(fill="x")
        self.install_button = ttk.Button(
            actions, text="Install PyInchant", style="Py.TButton", command=self._install
        )
        self.install_button.pack(side="left")
        self.uninstall_button = ttk.Button(
            actions, text="Uninstall", style="Secondary.TButton", command=self._uninstall
        )
        self.uninstall_button.pack(side="left", padx=9)
        ttk.Button(
            actions, text="Check status", style="Secondary.TButton", command=self._refresh_status
        ).pack(side="right")

        footer = tk.Frame(body, bg=CANVAS)
        footer.pack(fill="x", pady=(12, 0))
        tk.Label(
            footer, text="Cross-platform setup  •  CLI + GUI",
            bg=CANVAS, fg=MUTED, font=("Segoe UI", 8)
        ).pack(side="left")
        tk.Label(
            footer, text="C++ acceleration is optional",
            bg=CANVAS, fg=MUTED, font=("Segoe UI", 8)
        ).pack(side="right")

    def _browse(self) -> None:
        selected = filedialog.askdirectory(title="Select the PyInchant source folder")
        if selected:
            self.source.set(selected)

    def _set_busy(self, busy: bool) -> None:
        self.busy = busy
        state = "disabled" if busy else "normal"
        self.install_button.configure(state=state)
        self.uninstall_button.configure(state=state)
        self.source_entry.configure(state=state)
        if busy:
            self.progress.start(10)
        else:
            self.progress.stop()

    def _run_background(self, task) -> None:
        if self.busy:
            return
        self._set_busy(True)
        self.status_text.set("Working…")
        self.detail_text.set("Running the installer. This can take a little while.")

        def worker() -> None:
            try:
                result = task()
                self.events.put(("result", result))
            except Exception as error:  # UI boundary: surface unexpected installer errors.
                self.events.put(("error", error))

        threading.Thread(target=worker, daemon=True).start()

    def _install(self) -> None:
        source = self.source.get().strip()
        self._run_background(lambda: install_from_source(source))

    def _uninstall(self) -> None:
        if not messagebox.askyesno(
            "Uninstall PyInchant",
            "Remove PyInchant from the Python interpreter running this installer?",
            parent=self.root,
        ):
            return
        self._run_background(uninstall)

    def _refresh_status(self) -> None:
        status = installation_status()
        if status["installed"]:
            self.status_text.set(f"PyInchant {status['version']} is installed")
            native = "C++ extension detected" if status["native_module_available"] else "Python fallback active"
            self.detail_text.set(f"{native}  •  Python {status['python_version']}\n{status['python']}")
        else:
            self.status_text.set("PyInchant is not installed")
            self.detail_text.set(f"Python {status['python_version']}\n{status['python']}")

    def _poll_events(self) -> None:
        try:
            while True:
                kind, payload = self.events.get_nowait()
                self._set_busy(False)
                if kind == "error":
                    self.status_text.set("Installation could not be completed")
                    self.detail_text.set(str(payload))
                    messagebox.showerror("PyInchant Setup", str(payload), parent=self.root)
                else:
                    result = payload
                    self.detail_text.set(result.output[-1800:] or "Command completed.")
                    if result.succeeded:
                        self.status_text.set("Operation completed successfully")
                        self._refresh_status()
                        messagebox.showinfo(
                            "PyInchant Setup", "The operation completed successfully.",
                            parent=self.root
                        )
                    else:
                        self.status_text.set(f"Operation failed (exit code {result.returncode})")
                        messagebox.showerror(
                            "PyInchant Setup",
                            result.output[-3500:] or "The installer command failed.",
                            parent=self.root,
                        )
        except queue.Empty:
            pass
        self.root.after(120, self._poll_events)


def main() -> int:
    try:
        root = tk.Tk()
    except tk.TclError as error:
        print(f"Unable to start the graphical installer: {error}")
        return 2
    PyInchantInstaller(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
