"""
Base class for validation rules.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from ..models import Finding, RuleConfig, RuleSeverity


class BaseRule(ABC):
    """Base class for all validation rules."""
    
    def __init__(self, rule_id: str, config: RuleConfig):
        self.rule_id = rule_id
        self.config = config
        self.enabled = config.enabled
        self.severity = config.severity
        self.parameters = config.parameters or {}
    
    @abstractmethod
    def validate(self, metadata: Dict[str, Any]) -> List[Finding]:
        """
        Validate metadata against this rule.
        
        Args:
            metadata: The metadata record to validate
            
        Returns:
            List of findings (empty if validation passes)
        """
        pass
    
    def create_finding(
        self,
        message: str,
        field: Optional[str] = None,
        suggestion: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ) -> Finding:
        """
        Create a finding for this rule.
        
        Args:
            message: Description of the issue
            field: Metadata field that triggered the finding
            suggestion: Suggested improvement
            details: Additional context
            
        Returns:
            Finding instance
        """
        return Finding(
            rule_id=self.rule_id,
            severity=self.severity,
            message=message,
            field=field,
            suggestion=suggestion,
            details=details
        )
    
    def get_nested_value(self, metadata: Dict[str, Any], path: str) -> Any:
        """
        Get a nested value from metadata using dot notation.
        
        Args:
            metadata: The metadata dictionary
            path: Dot-separated path (e.g., "creators.0.name")
            
        Returns:
            The value at the path, or None if not found
        """
        keys = path.split('.')
        value = metadata
        
        try:
            for key in keys:
                if isinstance(value, list) and key.isdigit():
                    value = value[int(key)]
                elif isinstance(value, dict):
                    value = value.get(key)
                else:
                    return None
            return value
        except (KeyError, IndexError, TypeError, ValueError):
            return None
    
    def is_empty_value(self, value: Any) -> bool:
        """
        Check if a value is considered empty.
        
        Args:
            value: The value to check
            
        Returns:
            True if the value is empty
        """
        if value is None:
            return True
        if isinstance(value, str) and not value.strip():
            return True
        if isinstance(value, (list, dict)) and len(value) == 0:
            return True
        return False