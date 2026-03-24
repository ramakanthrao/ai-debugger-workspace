"""
JIRA Parser.

Extracts reproduction steps from JIRA issues.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
import re
import structlog

logger = structlog.get_logger()


@dataclass
class JiraIssue:
    """Parsed JIRA issue data."""
    key: str
    summary: str
    description: str
    steps_to_reproduce: str
    expected_result: str
    actual_result: str
    environment: str
    priority: str
    status: str
    labels: List[str] = field(default_factory=list)
    components: List[str] = field(default_factory=list)
    attachments: List[str] = field(default_factory=list)
    raw_data: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "key": self.key,
            "summary": self.summary,
            "description": self.description,
            "steps_to_reproduce": self.steps_to_reproduce,
            "expected_result": self.expected_result,
            "actual_result": self.actual_result,
            "environment": self.environment,
            "priority": self.priority,
            "status": self.status,
            "labels": self.labels,
            "components": self.components,
            "attachments": self.attachments,
        }


@dataclass 
class ParserConfig:
    """Configuration for JIRA parser."""
    step_fields: List[str] = field(default_factory=lambda: [
        "Steps to Reproduce",
        "Reproduction Steps",
        "STR",
        "Repro Steps",
        "Steps",
    ])
    expected_fields: List[str] = field(default_factory=lambda: [
        "Expected Result",
        "Expected Behavior",
        "Expected",
    ])
    actual_fields: List[str] = field(default_factory=lambda: [
        "Actual Result",
        "Actual Behavior",
        "Actual",
    ])
    environment_fields: List[str] = field(default_factory=lambda: [
        "Environment",
        "Browser",
        "Platform",
    ])


class JiraParser:
    """
    Parses JIRA issues to extract reproduction steps.
    
    Handles multiple field formats and falls back to parsing
    the description if dedicated fields are not found.
    
    Usage:
        parser = JiraParser()
        issue = parser.parse(jira_data)
        steps = issue.steps_to_reproduce
    """
    
    def __init__(self, config: Optional[ParserConfig] = None):
        """
        Initialize parser.
        
        Args:
            config: Parser configuration
        """
        self._config = config or ParserConfig()
    
    @property
    def config(self) -> ParserConfig:
        """Get parser configuration."""
        return self._config
    
    def parse(self, issue_data: Dict[str, Any]) -> JiraIssue:
        """
        Parse JIRA issue data into structured format.
        
        Args:
            issue_data: Raw JIRA API response
        
        Returns:
            Parsed issue
        """
        fields = issue_data.get("fields", {})
        
        # Extract basic fields
        key = issue_data.get("key", "UNKNOWN")
        summary = fields.get("summary", "")
        description = fields.get("description", "") or ""
        
        # Extract structured sections
        steps = self._extract_steps(fields, description)
        expected = self._extract_section(fields, description, self._config.expected_fields, "expected")
        actual = self._extract_section(fields, description, self._config.actual_fields, "actual")
        environment = self._extract_environment(fields, description)
        
        # Extract metadata
        priority_obj = fields.get("priority", {})
        priority = priority_obj.get("name", "Unknown") if isinstance(priority_obj, dict) else str(priority_obj)
        
        status_obj = fields.get("status", {})
        status = status_obj.get("name", "Unknown") if isinstance(status_obj, dict) else str(status_obj)
        
        labels = fields.get("labels", []) or []
        
        components_raw = fields.get("components", []) or []
        components = [c.get("name", "") for c in components_raw if isinstance(c, dict)]
        
        attachments_raw = fields.get("attachment", []) or []
        attachments = [a.get("filename", "") for a in attachments_raw if isinstance(a, dict)]
        
        issue = JiraIssue(
            key=key,
            summary=summary,
            description=description,
            steps_to_reproduce=steps,
            expected_result=expected,
            actual_result=actual,
            environment=environment,
            priority=priority,
            status=status,
            labels=labels,
            components=components,
            attachments=attachments,
            raw_data=issue_data,
        )
        
        logger.info("parsed_jira_issue", key=key, has_steps=bool(steps))
        return issue
    
    def extract_steps(self, issue_data: Dict[str, Any]) -> str:
        """
        Extract reproduction steps from JIRA issue.
        
        This is a convenience method for backward compatibility.
        
        Args:
            issue_data: JIRA issue data
        
        Returns:
            Steps as text
        """
        fields = issue_data.get("fields", {})
        description = fields.get("description", "") or ""
        return self._extract_steps(fields, description)
    
    def _extract_steps(self, fields: Dict[str, Any], description: str) -> str:
        """Extract steps from fields or description."""
        # Check custom/dedicated fields first
        for field_name in self._config.step_fields:
            value = self._find_field(fields, field_name)
            if value:
                return value
        
        # Fall back to parsing description
        steps = self._extract_from_description(
            description,
            self._config.step_fields,
        )
        
        return steps or description
    
    def _extract_section(
        self,
        fields: Dict[str, Any],
        description: str,
        field_names: List[str],
        section_type: str,
    ) -> str:
        """Extract a section from fields or description."""
        # Check dedicated fields
        for field_name in field_names:
            value = self._find_field(fields, field_name)
            if value:
                return value
        
        # Fall back to parsing description
        return self._extract_from_description(description, field_names)
    
    def _extract_environment(self, fields: Dict[str, Any], description: str) -> str:
        """Extract environment information."""
        parts = []
        
        # Check dedicated fields
        for field_name in self._config.environment_fields:
            value = self._find_field(fields, field_name)
            if value:
                parts.append(value)
        
        # Check common environment fields
        env_field = fields.get("environment")
        if env_field and env_field not in parts:
            parts.append(env_field)
        
        if parts:
            return "\n".join(parts)
        
        # Fall back to parsing description
        return self._extract_from_description(description, self._config.environment_fields)
    
    def _find_field(self, fields: Dict[str, Any], name: str) -> Optional[str]:
        """Find a field by name (handles custom fields)."""
        name_lower = name.lower()
        
        # Check direct match (case-insensitive)
        for key, value in fields.items():
            if key.lower() == name_lower:
                if isinstance(value, str) and value:
                    return value
                elif isinstance(value, dict):
                    # Handle Atlassian Document Format (ADF)
                    content = self._extract_adf_text(value)
                    if content:
                        return content
        
        # Check custom fields by their name property
        for key, value in fields.items():
            if key.startswith("customfield_"):
                if isinstance(value, dict):
                    field_name = value.get("name", "")
                    if field_name.lower() == name_lower:
                        return value.get("value", "")
                elif isinstance(value, str) and value:
                    # Custom field might have our value directly
                    return value
        
        return None
    
    def _extract_adf_text(self, adf: Dict[str, Any]) -> str:
        """Extract text from Atlassian Document Format."""
        if not isinstance(adf, dict):
            return ""
        
        text_parts = []
        content = adf.get("content", [])
        
        for block in content:
            if isinstance(block, dict):
                block_type = block.get("type", "")
                
                if block_type == "paragraph":
                    for item in block.get("content", []):
                        if item.get("type") == "text":
                            text_parts.append(item.get("text", ""))
                    text_parts.append("\n")
                    
                elif block_type == "bulletList" or block_type == "orderedList":
                    for i, item in enumerate(block.get("content", []), 1):
                        if item.get("type") == "listItem":
                            prefix = f"{i}. " if block_type == "orderedList" else "• "
                            for para in item.get("content", []):
                                if para.get("type") == "paragraph":
                                    for text_item in para.get("content", []):
                                        if text_item.get("type") == "text":
                                            text_parts.append(f"{prefix}{text_item.get('text', '')}\n")
        
        return "".join(text_parts).strip()
    
    def _extract_from_description(
        self,
        description: str,
        section_names: List[str],
    ) -> str:
        """Extract a section from description text."""
        if not description:
            return ""
        
        # Build pattern from section names
        names_pattern = "|".join(re.escape(name) for name in section_names)
        
        # Look for section headers
        patterns = [
            rf"(?:{names_pattern})[:\s]*\n(.*?)(?:\n\n|\n(?:[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?:)|\Z)",
            rf"(?:{names_pattern})[:\s]*(.*?)(?:\n\n|\n(?:[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?:)|\Z)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description, re.DOTALL | re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return ""
    
    def validate_issue(self, issue: JiraIssue) -> List[str]:
        """
        Validate that issue has required fields.
        
        Args:
            issue: Parsed issue
        
        Returns:
            List of validation warnings
        """
        warnings = []
        
        if not issue.steps_to_reproduce:
            warnings.append("No reproduction steps found")
        
        if not issue.expected_result:
            warnings.append("No expected result found")
        
        if len(issue.steps_to_reproduce) < 10:
            warnings.append("Reproduction steps seem too short")
        
        return warnings
