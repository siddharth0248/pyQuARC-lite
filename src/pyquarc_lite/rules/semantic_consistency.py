"""
Semantic consistency validation rule.
"""

from datetime import datetime
from typing import Any, Dict, List
from .base import BaseRule
from ..models import Finding


class SemanticConsistencyRule(BaseRule):
    """Validates semantic consistency across metadata fields."""
    
    def validate(self, metadata: Dict[str, Any]) -> List[Finding]:
        """
        Validate semantic consistency.
        
        Args:
            metadata: The metadata record to validate
            
        Returns:
            List of findings for semantic inconsistencies
        """
        findings = []
        
        if not self.enabled:
            return findings
        
        # Check date consistency
        self._check_date_consistency(metadata, findings)
        
        # Check geographic coordinate validity
        self._check_geographic_coordinates(metadata, findings)
        
        # Check creator-contributor consistency
        self._check_creator_consistency(metadata, findings)
        
        return findings
    
    def _check_date_consistency(self, metadata: Dict[str, Any], findings: List[Finding]):
        """Check that dates are in logical order."""
        dates = metadata.get("dates", [])
        
        if not isinstance(dates, list):
            return
        
        date_values = {}
        
        # Parse dates
        for date_entry in dates:
            if not isinstance(date_entry, dict):
                continue
                
            date_type = date_entry.get("type", "")
            date_value = date_entry.get("value", "")
            
            try:
                parsed_date = datetime.fromisoformat(date_value.replace('Z', '+00:00'))
                date_values[date_type] = parsed_date
            except (ValueError, AttributeError):
                continue
        
        # Check logical order
        if "created" in date_values and "published" in date_values:
            if date_values["created"] > date_values["published"]:
                findings.append(self.create_finding(
                    message="Creation date is after publication date",
                    field="dates",
                    suggestion="Ensure creation date precedes publication date"
                ))
        
        if "submitted" in date_values and "accepted" in date_values:
            if date_values["submitted"] > date_values["accepted"]:
                findings.append(self.create_finding(
                    message="Submission date is after acceptance date",
                    field="dates",
                    suggestion="Ensure submission date precedes acceptance date"
                ))
    
    def _check_geographic_coordinates(self, metadata: Dict[str, Any], findings: List[Finding]):
        """Check geographic coordinate validity."""
        spatial = metadata.get("spatial", {})
        
        if not isinstance(spatial, dict):
            return
        
        # Check latitude bounds
        lat = spatial.get("latitude")
        if lat is not None:
            try:
                lat_val = float(lat)
                if not -90 <= lat_val <= 90:
                    findings.append(self.create_finding(
                        message=f"Latitude {lat_val} is outside valid range (-90 to 90)",
                        field="spatial.latitude",
                        suggestion="Ensure latitude is between -90 and 90 degrees"
                    ))
            except (ValueError, TypeError):
                findings.append(self.create_finding(
                    message=f"Invalid latitude format: {lat}",
                    field="spatial.latitude",
                    suggestion="Latitude should be a numeric value"
                ))
        
        # Check longitude bounds
        lon = spatial.get("longitude")
        if lon is not None:
            try:
                lon_val = float(lon)
                if not -180 <= lon_val <= 180:
                    findings.append(self.create_finding(
                        message=f"Longitude {lon_val} is outside valid range (-180 to 180)",
                        field="spatial.longitude",
                        suggestion="Ensure longitude is between -180 and 180 degrees"
                    ))
            except (ValueError, TypeError):
                findings.append(self.create_finding(
                    message=f"Invalid longitude format: {lon}",
                    field="spatial.longitude",
                    suggestion="Longitude should be a numeric value"
                ))
    
    def _check_creator_consistency(self, metadata: Dict[str, Any], findings: List[Finding]):
        """Check consistency between creators and contributors."""
        creators = metadata.get("creators", [])
        contributors = metadata.get("contributors", [])
        
        if not isinstance(creators, list) or not isinstance(contributors, list):
            return
        
        # Extract creator names/ORCIDs
        creator_ids = set()
        for creator in creators:
            if isinstance(creator, dict):
                name = creator.get("name", "")
                orcid = creator.get("orcid", "")
                if name:
                    creator_ids.add(name)
                if orcid:
                    creator_ids.add(orcid)
        
        # Check for duplicate entries in contributors
        for i, contributor in enumerate(contributors):
            if isinstance(contributor, dict):
                name = contributor.get("name", "")
                orcid = contributor.get("orcid", "")
                
                if name in creator_ids or orcid in creator_ids:
                    findings.append(self.create_finding(
                        message=f"Person appears in both creators and contributors: {name or orcid}",
                        field=f"contributors.{i}",
                        suggestion="Avoid duplicating people between creators and contributors"
                    ))