"""envdoctor — diagnose a .env file before it breaks your app."""

from envdoctor.core import Issue, Report, check, parse_keys

__version__ = "0.1.0"
__all__ = ["Issue", "Report", "__version__", "check", "parse_keys"]
