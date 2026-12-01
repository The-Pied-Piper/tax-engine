"""Yukon (`CA-YT`): its artifact catalog, the `ca-yt/...` datasets, its capabilities, its trace
lines and its manifest.

Importing the package imports its `capabilities`, `trace` and `trace_english` packages.
"""

NAMESPACE = "ca-yt"

from tax_engine.jurisdictions.ca_yt import capabilities, trace, trace_english  # noqa: E402

__all__ = ["NAMESPACE", "capabilities", "trace", "trace_english"]
