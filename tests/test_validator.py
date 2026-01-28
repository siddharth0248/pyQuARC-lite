"""
Tests for the MetadataValidator class.
"""

import pytest
from pyquarc_lite import MetadataValidator
from pyquarc_lite.models import RuleSeverity


class TestMetadataValidator:
    """Test cases for MetadataValidator."""
    
    def test_init_default_profile(self):
        """Test validator initialization with default profile."""
        validator = MetadataValidator()
        assert validator.profile_name == "zenodo_basic"
        assert validator.profile.profile_name == "zenodo_basic"
    
    def test_init_custom_profile(self):
        """Test validator initialization with custom profile."""
        validator = MetadataValidator(profile="minimal")
        assert validator.profile_name == "minimal"
    
    def test_validate_valid_metadata(self):
        """Test validation of valid metadata."""
        metadata = {
            "title": "Test Dataset",
            "creators": [{"name": "Test Author"}],
            "description": "This is a comprehensive test dataset for validation purposes."
        }
        
        validator = MetadataValidator()
        results = validator.validate(metadata)
        
        assert results.status in ["PASS", "PASS_WITH_ADVISORIES"]
        assert results.profile == "zenodo_basic"
        assert results.summary.total_checks > 0
    
    def test_validate_missing_required_fields(self):
        """Test validation with missing required fields."""
        metadata = {
            "title": "Test Dataset"
            # Missing creators and description
        }
        
        validator = MetadataValidator()
        results = validator.validate(metadata)
        
        assert results.status == "PASS_WITH_WARNINGS"
        assert results.summary.warnings >= 2  # Missing creators and description
        
        # Check that findings mention missing fields
        finding_messages = [f.message for f in results.findings]
        assert any("creators" in msg for msg in finding_messages)
        assert any("description" in msg for msg in finding_messages)
    
    def test_validate_invalid_json(self):
        """Test validation with invalid JSON string."""
        invalid_json = '{"title": "Test", "invalid": }'
        
        validator = MetadataValidator()
        results = validator.validate(invalid_json)
        
        assert results.status == "ERROR"
        assert results.summary.errors == 1
        assert len(results.findings) == 1
        assert results.findings[0].rule_id == "json_parse"
    
    def test_validate_json_string(self):
        """Test validation with valid JSON string."""
        metadata_json = '{"title": "Test Dataset", "creators": [{"name": "Author"}], "description": "Test description for validation purposes."}'
        
        validator = MetadataValidator()
        results = validator.validate(metadata_json)
        
        assert results.status in ["PASS", "PASS_WITH_ADVISORIES"]
        assert results.metadata_hash is not None
    
    def test_set_profile(self):
        """Test changing validation profile."""
        validator = MetadataValidator()
        assert validator.profile_name == "zenodo_basic"
        
        validator.set_profile("minimal")
        assert validator.profile_name == "minimal"
        assert validator.profile.profile_name == "minimal"
    
    def test_list_available_profiles(self):
        """Test listing available profiles."""
        validator = MetadataValidator()
        profiles = validator.list_available_profiles()
        
        assert isinstance(profiles, list)
        assert "zenodo_basic" in profiles
        assert "minimal" in profiles
    
    def test_get_profile_info(self):
        """Test getting profile information."""
        validator = MetadataValidator()
        info = validator.get_profile_info()
        
        assert info["name"] == "zenodo_basic"
        assert "description" in info
        assert "rules" in info
        assert isinstance(info["rules"], dict)
    
    def test_metadata_hash_consistency(self):
        """Test that identical metadata produces same hash."""
        metadata = {"title": "Test", "creators": [{"name": "Author"}]}
        
        validator = MetadataValidator()
        results1 = validator.validate(metadata.copy())
        results2 = validator.validate(metadata.copy())
        
        assert results1.metadata_hash == results2.metadata_hash
    
    def test_different_profiles_different_results(self):
        """Test that different profiles can produce different results."""
        metadata = {
            "title": "Test Dataset"
            # Minimal metadata to trigger different behaviors
        }
        
        validator_basic = MetadataValidator(profile="zenodo_basic")
        validator_minimal = MetadataValidator(profile="minimal")
        
        results_basic = validator_basic.validate(metadata)
        results_minimal = validator_minimal.validate(metadata)
        
        # Basic profile should have more warnings due to missing fields
        assert results_basic.summary.warnings >= results_minimal.summary.warnings