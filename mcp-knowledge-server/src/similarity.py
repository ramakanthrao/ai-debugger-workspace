"""
Similarity matching utilities.

Provides fuzzy matching and similarity calculations for:
- CSS selectors
- Error signatures
- General string matching
"""

import re
from difflib import SequenceMatcher
from typing import List


def fuzzy_match(s1: str, s2: str) -> float:
    """
    Calculate fuzzy match ratio between two strings.
    
    Args:
        s1: First string
        s2: Second string
        
    Returns:
        Match ratio from 0.0 to 1.0
    """
    if not s1 or not s2:
        return 0.0
    return SequenceMatcher(None, s1.lower(), s2.lower()).ratio()


def extract_selector_parts(selector: str) -> List[str]:
    """
    Extract parts from a CSS selector.
    
    Args:
        selector: CSS selector string
        
    Returns:
        List of selector parts (tags, classes, ids, attributes)
    """
    parts = []
    
    # Extract tag
    tag_match = re.match(r'^(\w+)', selector)
    if tag_match:
        parts.append(f"tag:{tag_match.group(1)}")
    
    # Extract classes
    for cls in re.findall(r'\.([\w-]+)', selector):
        parts.append(f"class:{cls}")
    
    # Extract ID
    id_match = re.search(r'#([\w-]+)', selector)
    if id_match:
        parts.append(f"id:{id_match.group(1)}")
    
    # Extract attributes
    for attr in re.findall(r'\[([^\]]+)\]', selector):
        parts.append(f"attr:{attr}")
    
    return parts


def selector_similarity(sel1: str, sel2: str) -> float:
    """
    Calculate similarity between two CSS selectors.
    
    Considers structural similarity, not just string matching.
    
    Args:
        sel1: First CSS selector
        sel2: Second CSS selector
        
    Returns:
        Similarity score from 0.0 to 1.0
    """
    parts1 = set(extract_selector_parts(sel1))
    parts2 = set(extract_selector_parts(sel2))
    
    if not parts1 or not parts2:
        return fuzzy_match(sel1, sel2)
    
    intersection = parts1 & parts2
    union = parts1 | parts2
    
    # Jaccard similarity
    return len(intersection) / len(union)


def normalize_error_signature(signature: str) -> str:
    """
    Normalize an error signature by removing dynamic parts.
    
    Args:
        signature: Error signature string
        
    Returns:
        Normalized signature
    """
    # Remove line numbers
    s = re.sub(r':\d+:\d+', ':X:X', signature)
    # Remove file paths (Unix and Windows)
    s = re.sub(r'[/\\][\w/\\.-]+\.(js|ts|py|java|cs)', '/FILE.ext', s)
    # Remove memory addresses
    s = re.sub(r'0x[0-9a-fA-F]+', '0xADDR', s)
    # Remove UUIDs
    s = re.sub(r'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}', 'UUID', s)
    # Remove timestamps
    s = re.sub(r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}', 'TIMESTAMP', s)
    return s


def error_signature_match(sig1: str, sig2: str) -> float:
    """
    Match error signatures.
    
    Handles dynamic parts like line numbers, file paths.
    
    Args:
        sig1: First error signature
        sig2: Second error signature
        
    Returns:
        Match score from 0.0 to 1.0
    """
    normalized1 = normalize_error_signature(sig1)
    normalized2 = normalize_error_signature(sig2)
    
    return fuzzy_match(normalized1, normalized2)


def levenshtein_distance(s1: str, s2: str) -> int:
    """
    Calculate Levenshtein edit distance between two strings.
    
    Args:
        s1: First string
        s2: Second string
        
    Returns:
        Edit distance (number of insertions, deletions, substitutions)
    """
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    
    if len(s2) == 0:
        return len(s1)
    
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    
    return previous_row[-1]


def levenshtein_similarity(s1: str, s2: str) -> float:
    """
    Calculate similarity based on Levenshtein distance.
    
    Args:
        s1: First string
        s2: Second string
        
    Returns:
        Similarity score from 0.0 to 1.0
    """
    if not s1 and not s2:
        return 1.0
    if not s1 or not s2:
        return 0.0
    
    max_len = max(len(s1), len(s2))
    distance = levenshtein_distance(s1, s2)
    return 1.0 - (distance / max_len)
