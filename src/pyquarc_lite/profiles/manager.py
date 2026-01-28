"""
Profile manager for loading and managing validation profiles.
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional
from ..models import ValidationProfile, RuleConfig, RuleSeverity


class ProfileManager:
    """Manages validation profiles."""
    
    def __init__(self, profile_dir: Optional[str] = None):
        """
        Initialize profile manager.
        
        Args:
            profile_dir: Directory containing profile files
        """
        if profile_dir is None:
            # Use default profiles directory
            self.profile_dir = Path(__file__).parent / "defaults"
        else:
            self.profile_dir = Path(profile_dir)
        
        self._profiles: Dict[str, ValidationProfile] = {}
        self._load_default_profiles()
    
    def _load_default_profiles(self):
        """Load default profiles."""
        # Create default profiles programmatically
        self._create_zenodo_basic_profile()
        self._create_zenodo_complete_profile()
        self._create_datacite_profile()
        self._create_minimal_profile()
    
    def _create_zenodo_basic_profile(self):
        """Create basic Zenodo validation profile."""
        profile = ValidationProfile(
            profile_name="zenodo_basic",
            description="Basic validation for Zenodo submissions",
            rules={
                "required_fields": RuleConfig(
                    enabled=True,
                    severity=RuleSeverity.WARNING,
                    parameters={"fields": ["title", "creators", "description"]}
                ),
                "identifier_format": RuleConfig(
                    enabled=True,
                    severity=RuleSeverity.ADVISORY,
                    parameters={"types": ["doi", "orcid"]}
                ),
                "controlled_vocabulary": RuleConfig(
                    enabled=True,
                    severity=RuleSeverity.ADVISORY
                ),
                "descriptiveness": RuleConfig(
                    enabled=True,
                    severity=RuleSeverity.ADVISORY,
                    parameters={
                        "min_description_length": 50,
                        "min_title_length": 10,
                        "min_keywords": 2
                    }
                )
            }
        )
        self._profiles["zenodo_basic"] = profile
    
    def _create_zenodo_complete_profile(self):
        """Create complete Zenodo validation profile."""
        profile = ValidationProfile(
            profile_name="zenodo_complete",
            description="Comprehensive validation for Zenodo submissions",
            rules={
                "required_fields": RuleConfig(
                    enabled=True,
                    severity=RuleSeverity.WARNING,
                    parameters={"fields": [
                        "title", "creators", "description", "subjects", "license"
                    ]}
                ),
                "identifier_format": RuleConfig(
                    enabled=True,
                    severity=RuleSeverity.WARNING,
                    parameters={"types": ["doi", "orcid", "ror"]}
                ),
                "controlled_vocabulary": RuleConfig(
                    enabled=True,
                    severity=RuleSeverity.WARNING
                ),
                "semantic_consistency": RuleConfig(
                    enabled=True,
                    severity=RuleSeverity.WARNING
                ),
                "descriptiveness": RuleConfig(
                    enabled=True,
                    severity=RuleSeverity.ADVISORY,
                    parameters={
                        "min_description_length": 100,
                        "min_title_length": 15,
                        "min_keywords": 5
                    }
                )
            }
        )
        self._profiles["zenodo_complete"] = profile
    
    def _create_datacite_profile(self):
        """Create DataCite validation profile."""
        profile = ValidationProfile(
            profile_name="datacite",
            description="DataCite metadata validation",
            rules={
                "required_fields": RuleConfig(
                    enabled=True,
                    severity=RuleSeverity.ERROR,
                    parameters={"fields": [
                        "title", "creators", "publisher", "publication_year", "resource_type"
                    ]}
                ),
                "identifier_format": RuleConfig(
                    enabled=True,
                    severity=RuleSeverity.ERROR,
                    parameters={"types": ["doi"]}
                ),
                "controlled_vocabulary": RuleConfig(
                    enabled=True,
                    severity=RuleSeverity.WARNING
                ),
                "semantic_consistency": RuleConfig(
                    enabled=True,
                    severity=RuleSeverity.WARNING
                )
            }
        )
        self._profiles["datacite"] = profile
    
    def _create_minimal_profile(self):
        """Create minimal validation profile."""
        profile = ValidationProfile(
            profile_name="minimal",
            description="Minimal validation checks",
            rules={
                "required_fields": RuleConfig(
                    enabled=True,
                    severity=RuleSeverity.WARNING,
                    parameters={"fields": ["title"]}
                ),
                "identifier_format": RuleConfig(
                    enabled=True,
                    severity=RuleSeverity.ADVISORY
                )
            }
        )
        self._profiles["minimal"] = profile
    
    def load_profile(self, profile_name: str) -> ValidationProfile:
        """
        Load a validation profile.
        
        Args:
            profile_name: Name of the profile to load
            
        Returns:
            The validation profile
            
        Raises:
            KeyError: If the profile is not found
        """
        if profile_name in self._profiles:
            return self._profiles[profile_name]
        
        # Try to load from file
        profile_file = self.profile_dir / f"{profile_name}.json"
        if profile_file.exists():
            with open(profile_file, 'r') as f:
                profile_data = json.load(f)
            
            profile = ValidationProfile(**profile_data)
            self._profiles[profile_name] = profile
            return profile
        
        raise KeyError(f"Profile '{profile_name}' not found")
    
    def list_profiles(self) -> List[str]:
        """
        List available profile names.
        
        Returns:
            List of profile names
        """
        profiles = list(self._profiles.keys())
        
        # Add profiles from files
        if self.profile_dir.exists():
            for profile_file in self.profile_dir.glob("*.json"):
                profile_name = profile_file.stem
                if profile_name not in profiles:
                    profiles.append(profile_name)
        
        return sorted(profiles)
    
    def save_profile(self, profile: ValidationProfile, overwrite: bool = False):
        """
        Save a validation profile to file.
        
        Args:
            profile: The profile to save
            overwrite: Whether to overwrite existing files
            
        Raises:
            FileExistsError: If file exists and overwrite is False
        """
        self.profile_dir.mkdir(parents=True, exist_ok=True)
        profile_file = self.profile_dir / f"{profile.profile_name}.json"
        
        if profile_file.exists() and not overwrite:
            raise FileExistsError(f"Profile file already exists: {profile_file}")
        
        with open(profile_file, 'w') as f:
            json.dump(profile.dict(), f, indent=2, default=str)
        
        # Cache the profile
        self._profiles[profile.profile_name] = profile