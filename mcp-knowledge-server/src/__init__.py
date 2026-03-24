"""
MCP Knowledge Server package.

Provides a Knowledge Base MCP server for storing and retrieving
learned fixes with success tracking and similarity-based search.
"""

from .knowledge_store import Fix, KnowledgeQuery, KnowledgeStore
from .server import KnowledgeMCPServer
from .similarity import (
    fuzzy_match,
    selector_similarity,
    error_signature_match,
    extract_selector_parts,
    normalize_error_signature,
    levenshtein_distance,
    levenshtein_similarity,
)

__all__ = [
    # Core classes
    "KnowledgeMCPServer",
    "KnowledgeStore",
    "Fix",
    "KnowledgeQuery",
    # Similarity functions
    "fuzzy_match",
    "selector_similarity",
    "error_signature_match",
    "extract_selector_parts",
    "normalize_error_signature",
    "levenshtein_distance",
    "levenshtein_similarity",
]
