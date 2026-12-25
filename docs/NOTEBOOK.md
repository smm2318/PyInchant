# PyInchant Notebook

PyInchant provides a stateful, IPython-style terminal notebook kernel. Code cells
share one namespace, so variables and functions remain available in later cells.
Notebook files use the JSON-based Jupyter Notebook \`.ipynb\` document structure.

## Start

\`\`\`powershell
pyinchant notebook
pyinchant notebook analysis.ipynb
\`\`\`

Enter Python code and press Enter. Multi-line blocks are supported. The final
expression is displayed automatically.

Commands:

- \`:help\` — show commands.
- \`:markdown TEXT\` — add a Markdown cell.
- \`:cells\` — list cells.
- \`:run-all\` — execute code cells from top to bottom.
- \`:save [FILE.ipynb]\` — save the current notebook.
- \`:load FILE.ipynb\` — open another notebook.
- \`:reset\` — reset variables and execution history, keeping cells.
- \`:exit\` — leave the notebook (an opened file is saved automatically).

The kernel provides \`In\` input history, \`Out\` result history, and
\`display(value)\`. Output, errors, and final expression values are stored per
cell. A failed cell does not terminate the kernel.

This first version is terminal-first. Browser UI, rich HTML/image rendering,
widgets, plotting integration, shell magics, and remote kernels are future work.
