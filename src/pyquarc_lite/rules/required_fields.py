"""
Required fields validation rule.
"""

from typing import Any, Dict, List
from .base import BaseRule
from ..models import Finding


class RequiredFieldsRule(BaseRule):
    """Validates that required metadata fields are present and non-empty."""
    
    def validate(self, metadata: Dict[str, Any]) -> List[Finding]:
        """
        Validate required fields are present.
        
        Args:
            metadata: The metadata record to validate
            
        Returns:
            List of findings for missing required fields
        """
        findings = []
        
        if not self.enabled:
            return findings
        
        # Get required fields from parameters
        required_fields = self.parameters.get("fields", [
            "title", "creators", "description"
        ])
        
        for field in required_fields:
            value = self.get_nested_value(metadata, field)
            
            if self.is_empty_value(value):
                findings.append(self.create_finding(
                    message=f"Required field '{field}' is missing or empty",
                    field=field,
                    suggestion=f"Please provide a value for the '{field}' field"
                ))
        
        return findings