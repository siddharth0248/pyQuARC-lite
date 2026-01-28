"""
Registry for validation rules.
"""

from typing import Dict, List, Type
from .base import BaseRule
from .required_fields import RequiredFieldsRule
from .identifier_format import IdentifierFormatRule
from .controlled_vocabulary import ControlledVocabularyRule
from .semantic_consistency import SemanticConsistencyRule
from .descriptiveness import DescriptivenessRule


class RuleRegistry:
    """Registry for managing validation rules."""
    
    def __init__(self):
        self._rules: Dict[str, Type[BaseRule]] = {}
        self._register_default_rules()
    
    def _register_default_rules(self):
        """Register the default set of validation rules."""
        self.register("required_fields", RequiredFieldsRule)
        self.register("identifier_format", IdentifierFormatRule)
        self.register("controlled_vocabulary", ControlledVocabularyRule)
        self.register("semantic_consistency", SemanticConsistencyRule)
        self.register("descriptiveness", DescriptivenessRule)
    
    def register(self, rule_id: str, rule_class: Type[BaseRule]):
        """
        Register a validation rule.
        
        Args:
            rule_id: Unique identifier for the rule
            rule_class: The rule class to register
        """
        self._rules[rule_id] = rule_class
    
    def get_rule_class(self, rule_id: str) -> Type[BaseRule]:
        """
        Get a rule class by ID.
        
        Args:
            rule_id: The rule identifier
            
        Returns:
            The rule class
            
        Raises:
            KeyError: If the rule is not registered
        """
        if rule_id not in self._rules:
            raise KeyError(f"Rule '{rule_id}' is not registered")
        return self._rules[rule_id]
    
    def list_rules(self) -> List[str]:
        """
        List all registered rule IDs.
        
        Returns:
            List of rule identifiers
        """
        return list(self._rules.keys())
    
    def is_registered(self, rule_id: str) -> bool:
        """
        Check if a rule is registered.
        
        Args:
            rule_id: The rule identifier
            
        Returns:
            True if the rule is registered
        """
        return rule_id in self._rules