"""Colorful, stateful terminal REPL for PyInchant."""

from __future__ import annotations

import builtins
import codeop
import keyword
from typing import Iterable

from prompt_toolkit import PromptSession
from prompt_toolkit.completion import Completer, Completion
from prompt_toolkit.formatted_text import HTML
from prompt_toolkit.history import InMemoryHistory
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.lexers import PygmentsLexer
from prompt_toolkit.styles import Style
from pygments.lexers import PythonLexer

from pyinchant.runtime.notebook import Notebook


_MAGIC_COMMANDS = (":help", ":exit", ":quit", ":reset", ":clear", ":history")
_MAGIC_NAMES = ("%time", "%timeit", "%who", "%whos", "%history", "%%time")


class PyInchantCompleter(Completer):
    """Complete Python keywords, built-ins, runtime names, and shell magics."""

    def __init__(self, notebook: Notebook) -> None:
        self.notebook = notebook

    def get_completions(self, document, complete_event) -> Iterable[Completion]:
        line = document.current_line_before_cursor.lstrip()
        if line.startswith(":"):
            text = line
            candidates = _MAGIC_COMMANDS
        elif line.startswith("%"):
            text = line
            candidates = _MAGIC_NAMES
        else:
            text = document.get_word_before_cursor()
            runtime_names = (
                name for name in self.notebook.namespace
                if not name.startswith("__")
            )
            candidates = set(keyword.kwlist) | set(dir(builtins)) | set(runtime_names)
        if not text:
            return

        for candidate in sorted(candidates):
            if candidate.startswith(text) and candidate != text:
                yield Completion(candidate, start_position=-len(text))


def _insert_pair(buffer, opening: str, closing: str) -> None:
    """Insert a matching pair using the public prompt_toolkit Document API."""
    document = buffer.document
    following = document.text_after_cursor[:1]
    if following == closing:
        buffer.cursor_right()
        return

    before = document.text_before_cursor[-1:]
    if opening in {"'", '"'} and before and (before.isalnum() or before == "_"):
        buffer.insert_text(opening)
        return

    buffer.insert_text(opening + closing)
    buffer.cursor_left()


def _key_bindings() -> KeyBindings:
    bindings = KeyBindings()
    pairs = {"(": ")", "[": "]", "{": "}", '"': '"', "'": "'"}

    for opening, closing in pairs.items():
        @bindings.add(opening)
        def insert_pair(event, opening=opening, closing=closing) -> None:
            _insert_pair(event.current_buffer, opening, closing)

    @bindings.add("enter")
    def submit_or_newline(event) -> None:
        buffer = event.current_buffer
        source = buffer.text
        if not source.strip():
            buffer.validate_and_handle()
            return

        stripped = source.lstrip()
        if stripped.startswith("%%"):
            body = stripped.partition("\n")[2]
            if body.strip() and source.endswith("\n"):
                buffer.validate_and_handle()
            else:
                buffer.insert_text("\n")
            return
        if stripped.startswith("%"):
            buffer.validate_and_handle()
            return

        try:
            complete = codeop.compile_command(source + "\n", symbol="exec")
        except (SyntaxError, OverflowError, ValueError):
            complete = True
        if complete is not None:
            buffer.validate_and_handle()
        else:
            buffer.insert_text("\n")

    return bindings


def _make_session(notebook: Notebook) -> PromptSession:
    style = Style.from_dict({
        "prompt": "bold ansimagenta",
        "completion-menu.completion": "bg:#28243a #e8e4f5",
        "completion-menu.completion.current": "bg:#7651d6 #ffffff",
        "completion-menu.meta.completion": "#aaa2c2",
        "scrollbar.background": "bg:#28243a",
        "scrollbar.button": "bg:#7651d6",
    })
    return PromptSession(
        history=InMemoryHistory(),
        completer=PyInchantCompleter(notebook),
        lexer=PygmentsLexer(PythonLexer),
        style=style,
        key_bindings=_key_bindings(),
        complete_while_typing=True,
        multiline=True,
        mouse_support=True,
    )


def _print_result(notebook: Notebook, source: str) -> None:
    result = notebook.execute_cell(source, store=False)
    if not result.text:
        return
    from prompt_toolkit import print_formatted_text

    safe_text = (
        result.text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
    color = "ansired" if not result.success else "ansigreen"
    print_formatted_text(HTML(f"<{color}>{safe_text}</{color}>"))


def run_repl() -> int:
    """Start the interactive PyInchant terminal shell."""
    notebook = Notebook()
    session = _make_session(notebook)

    from prompt_toolkit import print_formatted_text

    print_formatted_text(HTML(
        "<ansimagenta><b>PyInchant</b></ansimagenta> "
        "<ansigray>Interactive Shell</ansigray>"
    ))
    print_formatted_text(HTML(
        "<ansigray>Python-compatible runtime · type :help for commands · Ctrl+D to exit</ansigray>"
    ))

    while True:
        try:
            source = session.prompt(HTML("<prompt>>>> </prompt>"))
        except KeyboardInterrupt:
            print_formatted_text(HTML("<ansiyellow>Input cancelled</ansiyellow>"))
            continue
        except EOFError:
            print_formatted_text(HTML("<ansigray>Goodbye!</ansigray>"))
            return 0

        stripped = source.strip()
        if not stripped:
            continue
        if stripped in {":exit", ":quit"}:
            print_formatted_text(HTML("<ansigray>Goodbye!</ansigray>"))
            return 0
        if stripped == ":help":
            print_formatted_text(HTML(
                "<b>Shell commands</b>\n"
                "<ansimagenta>:help</ansimagenta>     Show this help\n"
                "<ansimagenta>:reset</ansimagenta>    Reset variables and history\n"
                "<ansimagenta>:history</ansimagenta>  Show executed inputs\n"
                "<ansimagenta>:clear</ansimagenta>    Clear the terminal\n"
                "<ansimagenta>:exit</ansimagenta>     Exit PyInchant\n\n"
                "<b>Notebook-style magics</b>\n"
                "%time, %%time, %timeit, %who, %whos, %history"
            ))
            continue
        if stripped == ":reset":
            notebook.reset()
            print_formatted_text(HTML("<ansigreen>Kernel reset.</ansigreen>"))
            continue
        if stripped == ":history":
            for index, item in enumerate(notebook.history, 1):
                print(f"{index}: {item}")
            continue
        if stripped == ":clear":
            print("\033[2J\033[H", end="")
            continue

        _print_result(notebook, source)


if __name__ == "__main__":
    raise SystemExit(run_repl())
