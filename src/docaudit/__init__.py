"""Evidence-first local document audit library."""
from .engine import audit
from .ingestion import ingest

__version__ = "0.1.0a3"
__all__ = ["audit", "ingest"]
