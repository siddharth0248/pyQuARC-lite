"""
Identifier format validation rule.
"""

import re
from typing import Any, Dict, List
from .base import BaseRule
from ..models import Finding


class IdentifierFormatRule(BaseRule):
    """Validates format of identifiers like DOI, ORCID, ROR."""
    
    # Regex patterns for different identifier types
    PATTERNS = {
        "doi": r"^10\.\d{4,}/[^\s]+$",
        "orcid": r"^0000-\d{4}-\d{4}-\d{3}[\dX]$",
        "ror": r"^https://ror\.org/0[a-z0-9]{6}[0-9]{2}$",
        "issn": r"^\d{4}-\d{3}[\dX]$",
        "isbn": r"^(?:97[89])?\d{9}[\dX]$"
    }
    
    def validate(self, metadata: Dict[str, Any]) -> List[Finding]:
        """
        Validate identifier formats.
        
        Args:
            metadata: The metadata record to validate
            
        Returns:
            List of findings for invalid identifier formats
        """
        findings = []
        
        if not self.enabled:
            return findings
        
        # Check identifiers in various fields
        self._check_identifiers_field(metadata, findings)
        self._check_creator_orcids(metadata, findings)
        self._check_doi_field(metadata, findings)
        
        return findings
    
    def _check_identifiers_field(self, metadata: Dict[str, Any], findings: List[Finding]):
        """Check identifiers in the identifiers field."""
        identifiers = metadata.get("identifiers", [])
        
        if not isinstance(identifiers, list):
            return
        
        for i, identifier in enumerate(identifiers):
            if not isinstance(identifier, dict):
                continue
                
            id_type = identifier.get("type", "").lower()
            id_value = identifier.get("value", "")
            
            if id_type in self.PATTERNS:
                if not re.match(self.PATTERNS[id_type], id_value):
                    findings.append(self.create_finding(
                        message=f"Invalid {id_type.upper()} format: {id_value}",
                        field=f"identifiers.{i}.value",
                        suggestion=f"Please check the {id_type.upper()} format"
                    ))
    
    def _check_creator_orcids(self, metadata: Dict[str, Any], findings: List[Finding]):
        """Check ORCID formats in creator fields."""
        creators = metadata.get("creators", [])
        
        if not isinstance(creators, list):
            return
        
        for i, creator in enumerate(creators):
            if not isinstance(creator, dict):
                continue
                
            orcid = creator.get("orcid", "")
            if orcid and not re.match(self.PATTERNS["orcid"], orcid):
                findings.append(self.create_finding(
                    message=f"Invalid ORCID format: {orcid}",
                    field=f"creators.{i}.orcid",
                    suggestion="ORCID should be in format: 0000-0000-0000-0000"
                ))
    
    def _check_doi_field(self, metadata: Dict[str, Any], findings: List[Finding]):
        """Check DOI in dedicated DOI field."""
        doi = metadata.get("doi", "")
        
        if doi and not re.match(self.PATTERNS["doi"], doi):
            findings.append(self.create_finding(
                message=f"Invalid DOI format: {doi}",
                field="doi",
                suggestion="DOI should be in format: 10.xxxx/xxxxx"
            ))