"""Northwest Territories (`CA-NT`): its artifact catalog, the `ca-nt/...` datasets, its
capabilities, its trace lines and its manifest.

Importing the package imports its `capabilities`, `trace` and `trace_english` packages.
"""

NAMESPACE = "ca-nt"

from tax_engine.jurisdictions.ca_nt import capabilities, trace, trace_english  # noqa: E402

__all__ = ["NAMESPACE", "capabilities", "trace", "trace_english"]
