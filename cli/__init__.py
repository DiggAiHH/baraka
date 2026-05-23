"""BARAKA CLI package.

Phase 13 packaging of the BARAKA methodology as an agent-native CLI.
Stdlib only. Pipx-installable. Subprocess-calls into existing scripts/
without ever duplicating their logic.

Versioning (see INTERFACES.md sec 7):
  0.1.0 - 2026-05-18 - Engine + INTERFACES + briefings (foundation only)
  0.2.0 - 2026-05-18 - CLI subcommands wired (cli/commands/)
  0.3.0 - 2026-05-18 - Plugin Skills shipped (plugin/) - end-to-end
"""

from __future__ import annotations

__version__ = "0.3.0"
__all__ = ["__version__"]
