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
INK = "#211A2D"
MUTED = "#7D7489"
CANVAS = "#F5F2FA"
WHITE = "#FFFFFF"
BORDER = "#E8E2F0"
PALE = "#F8F5FC"
RED = "#B42335"


class PyInchantInstaller:
    """Desktop installer with persistent actions and an in-window log."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("PyInchant Setup")
        self.root.geometry("860x680")
        self.root.minsize(760, 620)
        self.root.configure(bg=CANVAS)
        self.root.resizable(True, True)

        self.source = tk.StringVar(value=str(Path(__file__).resolve().parents[2]))
        self.status_text = tk.StringVar(value="Ready")
        self.detail_text = tk.StringVar(value="Choose the PyInchant source folder, then install.")
        self.events: queue.Queue[tuple[str, object]] = queue.Queue()
        self.busy = False

        self._configure_style()
        self._build()
        self._refresh_status()
        self.root.after(100, self._poll_events)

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
            padding=(18, 11),
            background=PURPLE,
            foreground=WHITE,
            borderwidth=0,
        )
        style.map("Py.TButton", background=[("active", PURPLE_DARK), ("disabled", "#BEB2D5")])
        style.configure(
            "Secondary.TButton",
            font=("Segoe UI", 10),
            padding=(14, 10),
            background="#F0EBF8",
            foreground=INK,
            borderwidth=0,
        )
        style.map("Secondary.TButton", background=[("active", "#E5DCF3")])

    def _build(self) -> None:
        # Fixed-height header: branding remains visible while the content resizes.
        header = tk.Frame(self.root, bg=INK, height=132)
        header.pack(fill="x")
        header.pack_propagate(False)

        brand = tk.Frame(header, bg=INK)
        brand.pack(fill="both", expand=True, padx=34, pady=22)

        mark = tk.Canvas(brand, width=58, height=58, bg=INK, highlightthickness=0)
        mark.pack(side="left", padx=(0, 17))
        mark.create_oval(2, 2, 56, 56, fill=PURPLE, outline="")
        mark.create_text(29, 29, text="P", fill=WHITE, font=("Segoe UI", 29, "bold"))

        title_area = tk.Frame(brand, bg=INK)
        title_area.pack(side="left", fill="y")
        tk.Label(
            title_area, text="PyInchant", bg=INK, fg=WHITE,
            font=("Segoe UI", 25, "bold")
        ).pack(anchor="w")
        tk.Label(
            title_area, text="PYTHON SIMPLICITY. PYINCHANT POWER.",
            bg=INK, fg="#C8BCE0", font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", pady=(3, 0))

        tk.Label(
            brand, text=f"DESKTOP SETUP   •   v{__version__}",
            bg=INK, fg="#D8CFE5", font=("Segoe UI", 9, "bold")
        ).pack(side="right", anchor="s", pady=5)

        main = tk.Frame(self.root, bg=CANVAS)
        main.pack(fill="both", expand=True, padx=30, pady=(22, 12))

        intro = tk.Frame(main, bg=CANVAS)
        intro.pack(fill="x", pady=(0, 16))
        tk.Label(
            intro, text="Install PyInchant", bg=CANVAS, fg=INK,
            font=("Segoe UI", 19, "bold")
        ).pack(anchor="w")
        tk.Label(
            intro,
            text="Install the framework into the Python interpreter shown below.",
            bg=CANVAS, fg=MUTED, font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(4, 0))

        # Source card.
        source_card = tk.Frame(
            main, bg=WHITE, highlightbackground=BORDER, highlightthickness=1
        )
        source_card.pack(fill="x", pady=(0, 13))
        source_inner = tk.Frame(source_card, bg=WHITE)
        source_inner.pack(fill="x", padx=18, pady=15)
        tk.Label(
            source_inner, text="SOURCE FOLDER", bg=WHITE, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w")
        source_row = tk.Frame(source_inner, bg=WHITE)
        source_row.pack(fill="x", pady=(8, 0))
        self.source_entry = tk.Entry(
            source_row, textvariable=self.source, relief="flat",
            bg="#F7F5FA", fg=INK, insertbackground=INK,
            font=("Segoe UI", 9), highlightthickness=1,
            highlightbackground=BORDER, highlightcolor=PURPLE,
        )
        self.source_entry.pack(side="left", fill="x", expand=True, ipady=10, padx=(0, 10))
        self.browse_button = ttk.Button(
            source_row, text="Browse…", style="Secondary.TButton", command=self._browse
        )
        self.browse_button.pack(side="right")

        # Status card.
        status_card = tk.Frame(
            main, bg=PALE, highlightbackground="#EEE8F6", highlightthickness=1
        )
        status_card.pack(fill="x", pady=(0, 13))
        status_inner = tk.Frame(status_card, bg=PALE)
        status_inner.pack(fill="x", padx=18, pady=13)
        self.status_label = tk.Label(
            status_inner, textvariable=self.status_text, bg=PALE, fg=PURPLE_DARK,
            font=("Segoe UI", 11, "bold")
        )
        self.status_label.pack(anchor="w")
        tk.Label(
            status_inner, textvariable=self.detail_text, bg=PALE, fg=MUTED,
            font=("Segoe UI", 9), wraplength=740, justify="left"
        ).pack(anchor="w", pady=(4, 0))

        self.progress = ttk.Progressbar(
            main, style="Py.Horizontal.TProgressbar", mode="indeterminate"
        )
        self.progress.pack(fill="x", pady=(0, 12))

        # The log stays inside the main window; long pip tracebacks no longer
        # create an enormous message box that hides the setup actions.
        log_heading = tk.Frame(main, bg=CANVAS)
        log_heading.pack(fill="x", pady=(0, 5))
        tk.Label(
            log_heading, text="INSTALLATION DETAILS", bg=CANVAS, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(side="left")
        ttk.Button(
            log_heading, text="Clear log", style="Secondary.TButton",
            command=self._clear_log
        ).pack(side="right")

        log_frame = tk.Frame(main, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        log_frame.pack(fill="both", expand=True)
        self.log = tk.Text(
            log_frame, height=7, wrap="word", state="disabled",
            bg=WHITE, fg="#4B4355", relief="flat", borderwidth=0,
            font=("Consolas", 8), padx=11, pady=9,
        )
        scrollbar = ttk.Scrollbar(log_frame, orient="vertical", command=self.log.yview)
        self.log.configure(yscrollcommand=scrollbar.set)
        self.log.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Persistent action bar at the bottom of the window.
        actions = tk.Frame(self.root, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        actions.pack(fill="x", side="bottom")
        action_inner = tk.Frame(actions, bg=WHITE)
        action_inner.pack(fill="x", padx=30, pady=15)
        self.install_button = ttk.Button(
            action_inner, text="Install PyInchant", style="Py.TButton", command=self._install
        )
        self.install_button.pack(side="left")
        self.uninstall_button = ttk.Button(
            action_inner, text="Uninstall", style="Secondary.TButton", command=self._uninstall
        )
        self.uninstall_button.pack(side="left", padx=(10, 0))
        self.status_button = ttk.Button(
            action_inner, text="Check status", style="Secondary.TButton",
            command=self._refresh_status
        )
        self.status_button.pack(side="right")

    def _append_log(self, text: str) -> None:
        self.log.configure(state="normal")
        self.log.insert("end", text.rstrip() + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _clear_log(self) -> None:
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")

    def _browse(self) -> None:
        selected = filedialog.askdirectory(title="Select the PyInchant source folder")
        if selected:
            self.source.set(selected)

    def _set_busy(self, busy: bool) -> None:
        self.busy = busy
        state = "disabled" if busy else "normal"
        for widget in (
            self.install_button, self.uninstall_button, self.browse_button,
            self.status_button, self.source_entry,
        ):
            widget.configure(state=state)
        if busy:
            self.progress.start(10)
        else:
            self.progress.stop()

    def _run_background(self, task, label: str) -> None:
        if self.busy:
            return
        self._set_busy(True)
        self.status_text.set(label)
        self.status_label.configure(fg=PURPLE_DARK)
        self.detail_text.set("Working in the background. You can read command output below.")
        self._append_log(f"\n--- {label} ---")

        def worker() -> None:
            try:
                self.events.put(("result", task()))
            except Exception as error:
                self.events.put(("error", error))

        threading.Thread(target=worker, daemon=True).start()

    def _install(self) -> None:
        source = self.source.get().strip()
        self._run_background(lambda: install_from_source(source), "Installing PyInchant…")

    def _uninstall(self) -> None:
        if not messagebox.askyesno(
            "Uninstall PyInchant",
            "Remove PyInchant from the Python interpreter running this setup?",
            parent=self.root,
        ):
            return
        self._run_background(uninstall, "Uninstalling PyInchant…")

    def _refresh_status(self) -> None:
        status = installation_status()
        if status["installed"]:
            self.status_text.set(f"PyInchant {status['version']} is installed")
            native = "C++ extension detected" if status["native_module_available"] else "Python fallback active"
            self.detail_text.set(
                f"{native}  •  Python {status['python_version']}\n{status['python']}"
            )
            self.status_label.configure(fg=PURPLE_DARK)
        else:
            self.status_text.set("PyInchant is not installed")
            self.detail_text.set(f"Python {status['python_version']}\n{status['python']}")
            self.status_label.configure(fg=INK)

    def _poll_events(self) -> None:
        try:
            while True:
                kind, payload = self.events.get_nowait()
                self._set_busy(False)
                if kind == "error":
                    message = str(payload)
                    self.status_text.set("Installer encountered an error")
                    self.detail_text.set(message.splitlines()[-1][:240])
                    self.status_label.configure(fg=RED)
                    self._append_log(message)
                else:
                    result = payload
                    self._append_log(result.output or "(No command output.)")
                    if result.succeeded:
                        self.status_text.set("Operation completed successfully")
                        self.status_label.configure(fg=PURPLE_DARK)
                        self._refresh_status()
                    else:
                        self.status_text.set(f"Operation failed (exit code {result.returncode})")
                        self.status_label.configure(fg=RED)
                        lines = result.output.strip().splitlines()
                        self.detail_text.set("\n".join(lines[-3:])[-420:] or "See installation details below.")
        except queue.Empty:
            pass
        self.root.after(100, self._poll_events)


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
