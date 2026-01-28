#!/usr/bin/env python3
"""
Example of creating a custom validation rule.
"""

import re
from typing import Any, Dict, List
from pyquarc_lite.rules.base import BaseRule
from pyquarc_lite.models import Finding, RuleConfig, RuleSeverity, ValidationProfile
from pyquarc_lite.validator import MetadataValidator
from pyquarc_lite.profiles import ProfileManager


class EmailFormatRule(BaseRule):
    """Custom rule to validate email format in contact fields."""
    
    EMAIL_PATTERN = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    def validate(self, metadata: Dict[str, Any]) -> List[Finding]:
        """Validate email formats in metadata."""
        findings = []
        
        if not self.enabled:
            return findings
        
        # Check contact email
        contact_email = metadata.get("contact_email", "")
        if contact_email and not re.match(self.EMAIL_PATTERN, contact_email):
            findings.append(self.create_finding(
                message=f"Invalid email format: {contact_email}",
                field="contact_email",
                suggestion="Provide a valid email address (e.g., user@example.com)"
            ))
        
        # Check creator emails
        creators = metadata.get("creators", [])
        if isinstance(creators, list):
            for i, creator in enumerate(creators):
                if isinstance(creator, dict):
                    email = creator.get("email", "")
                    if email and not re.match(self.EMAIL_PATTERN, email):
                        findings.append(self.create_finding(
                            message=f"Invalid creator email format: {email}",
                            field=f"creators.{i}.email",
                            suggestion="Provide a valid email address"
                        ))
        
        return findings


def main():
    """Demonstrate custom rule usage."""
    
    # Sample metadata with email fields
    metadata = {
        "title": "Research Dataset with Contact Information",
        "creators": [
            {
                "name": "Smith, John",
                "email": "john.smith@university.edu",
                "orcid": "0000-0000-0000-0000"
            },
            {
                "name": "Doe, Jane",
                "email": "invalid-email",  # Invalid email
                "orcid": "0000-0000-0000-0001"
            }
        ],
        "description": "A comprehensive dataset with contact information for researchers.",
        "contact_email": "contact@research-institute.org",
        "subjects": ["research", "data", "contact"]
    }
    
    # Create a custom profile with the email rule
    profile = ValidationProfile(
        profile_name="custom_with_email",
        description="Custom profile with email validation",
        rules={
            "required_fields": RuleConfig(
                enabled=True,
                severity=RuleSeverity.WARNING,
                parameters={"fields": ["title", "creators", "description"]}
            ),
            "email_format": RuleConfig(
                enabled=True,
                severity=RuleSeverity.WARNING
            )
        }
    )
    
    # Create validator with custom profile manager
    profile_manager = ProfileManager()
    
    # Register the custom rule
    from pyquarc_lite.rules.registry import RuleRegistry
    registry = RuleRegistry()
    registry.register("email_format", EmailFormatRule)
    
    # Create validator
    validator = MetadataValidator(profile_manager=profile_manager)
    validator.rule_registry = registry  # Use our custom registry
    
    # Manually set the profile (since it's not saved to file)
    validator.profile = profile
    validator.profile_name = profile.profile_name
    
    # Validate metadata
    print("Validating metadata with custom email rule...")
    results = validator.validate(metadata)
    
    print(f"Status: {results.status}")
    print(f"Profile: {results.profile}")
    print(f"Total checks: {results.summary.total_checks}")
    print(f"Warnings: {results.summary.warnings}")
    print()
    
    if results.findings:
        print("Findings:")
        for finding in results.findings:
            print(f"  [{finding.severity}] {finding.message}")
            if finding.field:
                print(f"    Field: {finding.field}")
            if finding.suggestion:
                print(f"    Suggestion: {finding.suggestion}")
            print()
    
    # Test with valid emails
    print("Testing with corrected metadata...")
    metadata["creators"][1]["email"] = "jane.doe@university.edu"
    
    results = validator.validate(metadata)
    print(f"Status: {results.status}")
    print(f"Warnings: {results.summary.warnings}")
    
    if results.summary.warnings == 0:
        print("All email formats are now valid!")


if __name__ == "__main__":
    main()