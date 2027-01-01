"""ReceiptGate: fail-closed proof-of-completion gate for AI agents."""

from .core import (
    append_ledger,
    load_contract,
    render_markdown,
    verify_contract,
    verify_ledger,
)

__version__ = "0.1.0"
__all__ = ["append_ledger", "load_contract", "render_markdown",
           "verify_contract", "verify_ledger", "__version__"]
