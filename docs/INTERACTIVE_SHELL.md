# PyInchant Interactive Shell

Running `pyinchant` with no command opens the interactive terminal shell:

```powershell
pyinchant
```

The shell uses the same stateful `Notebook` kernel as the browser notebook.
Variables, functions, runtime built-ins, execution history, and supported magic
commands therefore behave consistently between the two interfaces.

## Editing features

- Python syntax highlighting while typing.
- Purple prompt and colored completion menu.
- Live completion for Python keywords, built-ins, names in the PyInchant runtime,
  and shell commands. For example, type `pri` and press Tab to complete `print`.
- Automatic closing pairs for brackets and quotes.
- Enter executes a complete statement; incomplete compound statements continue
  on the next line. A blank line submits a compound block.
- Tab opens completion suggestions; use the arrow keys and Enter to accept.
- Ctrl+C cancels the current input. Ctrl+D exits the shell.

## Persistent kernel

The shell reuses the notebook kernel, so values remain available between inputs:

```python
>>> total = sum_ints([10, 20, 30])
>>> total
60
>>> total + 12
72
```

Multiline functions, loops, and conditional blocks are supported. The final
expression value is displayed automatically, and errors do not terminate the
shell.

## Commands

| Command | Action |
|---|---|
| `:help` | Show shell help |
| `:history` | Show executed inputs |
| `:reset` | Clear variables and execution history |
| `:clear` | Clear the terminal |
| `:exit` or `:quit` | Exit PyInchant |

Notebook-style magics are also supported: `%time`, `%%time`, `%timeit`,
`%who`, `%whos`, and `%history`.

## Dependencies

The interactive editor uses Prompt Toolkit for terminal editing and completion,
and Pygments for Python syntax highlighting. Both are installed automatically
when PyInchant is installed from its package metadata.

The browser notebook remains available separately:

```powershell
pyinchant notebook
```
