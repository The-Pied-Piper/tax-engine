"""Nunavut (`CA-NU`): its artifact catalog, the `ca-nu/...` datasets, its capabilities, its trace
lines and its manifest.

Importing the package imports its `capabilities`, `trace` and `trace_english` packages.
"""

NAMESPACE = "ca-nu"

from tax_engine.jurisdictions.ca_nu import capabilities, trace, trace_english  # noqa: E402

__all__ = ["NAMESPACE", "capabilities", "trace", "trace_english"]
