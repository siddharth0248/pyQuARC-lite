"""
Controlled vocabulary validation rule.
"""

from typing import Any, Dict, List, Set
from .base import BaseRule
from ..models import Finding


class ControlledVocabularyRule(BaseRule):
    """Validates values against controlled vocabularies."""
    
    # Standard controlled vocabularies
    VOCABULARIES = {
        "language": {
            "en", "es", "fr", "de", "it", "pt", "ru", "zh", "ja", "ko",
            "ar", "hi", "nl", "sv", "no", "da", "fi", "pl", "cs", "hu"
        },
        "license": {
            "CC0-1.0", "CC-BY-4.0", "CC-BY-SA-4.0", "CC-BY-NC-4.0",
            "CC-BY-NC-SA-4.0", "MIT", "Apache-2.0", "GPL-3.0",
            "BSD-3-Clause", "proprietary", "other", "cc-zero"
        },
        "resource_type": {
            "dataset", "publication", "software", "image", "video",
            "audio", "model", "workflow", "presentation", "poster", 
            "lesson", "other"
        },
        "date_type": {
            "created", "published", "updated", "submitted", "accepted",
            "available", "collected", "valid"
        }
    }
    
    def validate(self, metadata: Dict[str, Any]) -> List[Finding]:
        """
        Validate controlled vocabulary values.
        
        Args:
            metadata: The metadata record to validate
            
        Returns:
            List of findings for invalid vocabulary values
        """
        findings = []
        
        if not self.enabled:
            return findings
        
        # Check language
        self._check_language(metadata, findings)
        
        # Check license
        self._check_license(metadata, findings)
        
        # Check resource type
        self._check_resource_type(metadata, findings)
        
        # Check date types
        self._check_date_types(metadata, findings)
        
        return findings
    
    def _check_language(self, metadata: Dict[str, Any], findings: List[Finding]):
        """Check language code validity."""
        language = metadata.get("language", "")
        
        if language and language not in self.VOCABULARIES["language"]:
            findings.append(self.create_finding(
                message=f"Unknown language code: {language}",
                field="language",
                suggestion="Use ISO 639-1 language codes (e.g., 'en', 'es', 'fr')"
            ))
    
    def _check_license(self, metadata: Dict[str, Any], findings: List[Finding]):
        """Check license identifier validity."""
        license_id = metadata.get("license", "")
        
        if license_id and license_id not in self.VOCABULARIES["license"]:
            findings.append(self.create_finding(
                message=f"Unknown license identifier: {license_id}",
                field="license",
                suggestion="Use standard license identifiers (e.g., 'CC-BY-4.0', 'MIT')"
            ))
    
    def _check_resource_type(self, metadata: Dict[str, Any], findings: List[Finding]):
        """Check resource type validity."""
        resource_type = metadata.get("resource_type", "")
        
        if resource_type and resource_type not in self.VOCABULARIES["resource_type"]:
            findings.append(self.create_finding(
                message=f"Unknown resource type: {resource_type}",
                field="resource_type",
                suggestion="Use standard resource types (e.g., 'dataset', 'publication', 'software')"
            ))
    
    def _check_date_types(self, metadata: Dict[str, Any], findings: List[Finding]):
        """Check date type validity."""
        dates = metadata.get("dates", [])
        
        if not isinstance(dates, list):
            return
        
        for i, date_entry in enumerate(dates):
            if not isinstance(date_entry, dict):
                continue
                
            date_type = date_entry.get("type", "")
            if date_type and date_type not in self.VOCABULARIES["date_type"]:
                findings.append(self.create_finding(
                    message=f"Unknown date type: {date_type}",
                    field=f"dates.{i}.type",
                    suggestion="Use standard date types (e.g., 'created', 'published', 'updated')"
                ))