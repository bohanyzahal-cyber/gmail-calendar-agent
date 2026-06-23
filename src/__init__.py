"""Gmail & Calendar scheduling agent — core package.

Two execution modes:
  * mock  — offline, deterministic in-memory backends (for tests & experiments)
  * live  — real Google Gmail/Calendar APIs

Set the mode with the AGENT_MODE environment variable (default: "mock").
"""

__version__ = "0.2.0"
