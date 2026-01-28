"""
Main metadata validator for pyQuARC-lite.
"""

import hashlib
import json
from typing import Any, Dict, List, Optional, Union
from .models import ValidationResult, ValidationSummary, Finding, RuleSeverity
from .profiles import ProfileManager
from .rules import RuleRegistry


class MetadataValidator:
    """Main validator for metadata quality assessment."""
    
    def __init__(self, profile: str = "zenodo_basic", profile_manager: Optional[ProfileManager] = None):
        """
        Initialize the metadata validator.
        
        Args:
            profile: Name of the validation profile to use
            profile_manager: Custom profile manager (optional)
        """
        self.profile_manager = profile_manager or ProfileManager()
        self.rule_registry = RuleRegistry()
        self.profile_name = profile
        self._load_profile()
    
    def _load_profile(self):
        """Load the validation profile."""
        self.profile = self.profile_manager.load_profile(self.profile_name)
    
    def validate(self, metadata: Union[Dict[str, Any], str]) -> ValidationResult:
        """
        Validate metadata against the loaded profile.
        
        Args:
            metadata: Metadata to validate (dict or JSON string)
            
        Returns:
            Validation results
        """
        # Parse metadata if it's a string
        if isinstance(metadata, str):
            try:
                metadata = json.loads(metadata)
            except json.JSONDecodeError as e:
                return ValidationResult(
                    status="ERROR",
                    profile=self.profile_name,
                    summary=ValidationSummary(total_checks=0, passed=0, errors=1),
                    findings=[Finding(
                        rule_id="json_parse",
                        severity=RuleSeverity.ERROR,
                        message=f"Invalid JSON format: {str(e)}",
                        suggestion="Ensure metadata is valid JSON"
                    )]
                )
        
        # Calculate metadata hash
        metadata_hash = self._calculate_hash(metadata)
        
        # Run validation rules
        all_findings = []
        total_checks = 0
        
        for rule_id, rule_config in self.profile.rules.items():
            if not rule_config.enabled:
                continue
            
            try:
                rule_class = self.rule_registry.get_rule_class(rule_id)
                rule_instance = rule_class(rule_id, rule_config)
                findings = rule_instance.validate(metadata)
                all_findings.extend(findings)
                total_checks += 1
            except KeyError:
                # Rule not found - add warning
                all_findings.append(Finding(
                    rule_id=rule_id,
                    severity=RuleSeverity.WARNING,
                    message=f"Unknown rule: {rule_id}",
                    suggestion="Check profile configuration"
                ))
            except Exception as e:
                # Rule execution error
                all_findings.append(Finding(
                    rule_id=rule_id,
                    severity=RuleSeverity.ERROR,
                    message=f"Rule execution error: {str(e)}",
                    suggestion="Check rule configuration and metadata format"
                ))
        
        # Calculate summary statistics
        summary = self._calculate_summary(total_checks, all_findings)
        
        # Determine overall status
        status = self._determine_status(summary)
        
        return ValidationResult(
            status=status,
            profile=self.profile_name,
            summary=summary,
            findings=all_findings,
            metadata_hash=metadata_hash
        )
    
    def _calculate_hash(self, metadata: Dict[str, Any]) -> str:
        """Calculate hash of metadata for caching/comparison."""
        metadata_str = json.dumps(metadata, sort_keys=True, separators=(',', ':'))
        return hashlib.sha256(metadata_str.encode()).hexdigest()[:16]
    
    def _calculate_summary(self, total_checks: int, findings: List[Finding]) -> ValidationSummary:
        """Calculate validation summary statistics."""
        errors = sum(1 for f in findings if f.severity == RuleSeverity.ERROR)
        warnings = sum(1 for f in findings if f.severity == RuleSeverity.WARNING)
        advisories = sum(1 for f in findings if f.severity == RuleSeverity.ADVISORY)
        passed = total_checks - len([f for f in findings if f.rule_id != "json_parse"])
        
        return ValidationSummary(
            total_checks=total_checks,
            passed=max(0, passed),
            errors=errors,
            warnings=warnings,
            advisories=advisories
        )
    
    def _determine_status(self, summary: ValidationSummary) -> str:
        """Determine overall validation status."""
        if summary.errors > 0:
            return "FAIL"
        elif summary.warnings > 0:
            return "PASS_WITH_WARNINGS"
        elif summary.advisories > 0:
            return "PASS_WITH_ADVISORIES"
        else:
            return "PASS"
    
    def set_profile(self, profile_name: str):
        """
        Change the validation profile.
        
        Args:
            profile_name: Name of the new profile
        """
        self.profile_name = profile_name
        self._load_profile()
    
    def list_available_profiles(self) -> List[str]:
        """
        List available validation profiles.
        
        Returns:
            List of profile names
        """
        return self.profile_manager.list_profiles()
    
    def get_profile_info(self) -> Dict[str, Any]:
        """
        Get information about the current profile.
        
        Returns:
            Profile information
        """
        return {
            "name": self.profile.profile_name,
            "description": self.profile.description,
            "version": self.profile.version,
            "rules": {
                rule_id: {
                    "enabled": config.enabled,
                    "severity": config.severity.value,
                    "parameters": config.parameters
                }
                for rule_id, config in self.profile.rules.items()
            }
        }