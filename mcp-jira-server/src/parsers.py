"""
Bug Report Parsers.

Extracts structured data from JIRA bug descriptions.
"""

from typing import Any, Dict, List, Optional
import re
import structlog

logger = structlog.get_logger()


class BugReportParser:
    """
    Parses bug report descriptions to extract structured data.
    """
    
    def extract_steps_to_reproduce(self, description: str) -> List[str]:
        """
        Extract steps to reproduce from description.
        
        Args:
            description: Bug description text
        
        Returns:
            List of step strings
        """
        if not description:
            return []
        
        steps = []
        
        # Look for "Steps to Reproduce" section
        patterns = [
            r"steps?\s*(?:to)?\s*reproduce[:\s]*\n?(.*?)(?=expected|actual|$)",
            r"reproduction\s*steps?[:\s]*\n?(.*?)(?=expected|actual|$)",
            r"how\s*to\s*reproduce[:\s]*\n?(.*?)(?=expected|actual|$)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description, re.I | re.S)
            if match:
                steps_text = match.group(1)
                steps = self._parse_numbered_list(steps_text)
                if steps:
                    break
        
        return steps
    
    def extract_expected_result(self, description: str) -> str:
        """Extract expected result from description."""
        patterns = [
            r"expected\s*(?:result|behavior|outcome)?[:\s]*\n?(.*?)(?=actual|$)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description, re.I | re.S)
            if match:
                return match.group(1).strip()
        
        return ""
    
    def extract_actual_result(self, description: str) -> str:
        """Extract actual result from description."""
        patterns = [
            r"actual\s*(?:result|behavior|outcome)?[:\s]*\n?(.*?)$",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description, re.I | re.S)
            if match:
                return match.group(1).strip()
        
        return ""
    
    def extract_credentials(self, description: str) -> Dict[str, str]:
        """Extract login credentials if mentioned."""
        creds = {}
        
        # Username patterns
        user_match = re.search(
            r"(?:user(?:name)?|login|email)[:\s]*([^\s\n]+)",
            description, re.I
        )
        if user_match:
            creds["username"] = user_match.group(1)
        
        # Password patterns
        pass_match = re.search(
            r"(?:pass(?:word)?|pwd)[:\s]*([^\s\n]+)",
            description, re.I
        )
        if pass_match:
            creds["password"] = pass_match.group(1)
        
        return creds
    
    def extract_url(self, description: str) -> Optional[str]:
        """Extract URL from description."""
        url_match = re.search(
            r"https?://[^\s<>\"]+",
            description
        )
        return url_match.group(0) if url_match else None
    
    def _parse_numbered_list(self, text: str) -> List[str]:
        """Parse numbered or bulleted list."""
        steps = []
        
        # Split by numbered items (1. 2. etc.) or bullets
        lines = re.split(r"\n\s*(?:\d+[.)]\s*|[-*•]\s*)", text)
        
        for line in lines:
            line = line.strip()
            if line and len(line) > 3:  # Skip very short lines
                steps.append(line)
        
        return steps
    
    def parse_full_report(self, description: str) -> Dict[str, Any]:
        """
        Parse full bug report into structured data.
        
        Args:
            description: Full bug description
        
        Returns:
            Structured bug report dict
        """
        return {
            "steps_to_reproduce": self.extract_steps_to_reproduce(description),
            "expected_result": self.extract_expected_result(description),
            "actual_result": self.extract_actual_result(description),
            "url": self.extract_url(description),
            "credentials": self.extract_credentials(description),
        }
