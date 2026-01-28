"""
Tests for validation rules.
"""

import pytest
from pyquarc_lite.models import RuleConfig, RuleSeverity
from pyquarc_lite.rules import (
    RequiredFieldsRule,
    IdentifierFormatRule,
    ControlledVocabularyRule,
    SemanticConsistencyRule,
    DescriptivenessRule
)


class TestRequiredFieldsRule:
    """Test cases for RequiredFieldsRule."""
    
    def test_all_required_fields_present(self):
        """Test when all required fields are present."""
        config = RuleConfig(
            enabled=True,
            severity=RuleSeverity.WARNING,
            parameters={"fields": ["title", "creators"]}
        )
        rule = RequiredFieldsRule("required_fields", config)
        
        metadata = {
            "title": "Test Dataset",
            "creators": [{"name": "Author"}]
        }
        
        findings = rule.validate(metadata)
        assert len(findings) == 0
    
    def test_missing_required_fields(self):
        """Test when required fields are missing."""
        config = RuleConfig(
            enabled=True,
            severity=RuleSeverity.WARNING,
            parameters={"fields": ["title", "creators", "description"]}
        )
        rule = RequiredFieldsRule("required_fields", config)
        
        metadata = {
            "title": "Test Dataset"
            # Missing creators and description
        }
        
        findings = rule.validate(metadata)
        assert len(findings) == 2
        assert all(f.severity == RuleSeverity.WARNING for f in findings)
        assert any("creators" in f.message for f in findings)
        assert any("description" in f.message for f in findings)
    
    def test_empty_required_fields(self):
        """Test when required fields are empty."""
        config = RuleConfig(
            enabled=True,
            severity=RuleSeverity.WARNING,
            parameters={"fields": ["title", "description"]}
        )
        rule = RequiredFieldsRule("required_fields", config)
        
        metadata = {
            "title": "",
            "description": "   "  # Whitespace only
        }
        
        findings = rule.validate(metadata)
        assert len(findings) == 2


class TestIdentifierFormatRule:
    """Test cases for IdentifierFormatRule."""
    
    def test_valid_doi(self):
        """Test valid DOI format."""
        config = RuleConfig(enabled=True, severity=RuleSeverity.WARNING)
        rule = IdentifierFormatRule("identifier_format", config)
        
        metadata = {
            "identifiers": [
                {"type": "doi", "value": "10.5281/zenodo.1234567"}
            ]
        }
        
        findings = rule.validate(metadata)
        assert len(findings) == 0
    
    def test_invalid_doi(self):
        """Test invalid DOI format."""
        config = RuleConfig(enabled=True, severity=RuleSeverity.WARNING)
        rule = IdentifierFormatRule("identifier_format", config)
        
        metadata = {
            "identifiers": [
                {"type": "doi", "value": "invalid-doi"}
            ]
        }
        
        findings = rule.validate(metadata)
        assert len(findings) == 1
        assert "Invalid DOI format" in findings[0].message
    
    def test_valid_orcid(self):
        """Test valid ORCID format."""
        config = RuleConfig(enabled=True, severity=RuleSeverity.WARNING)
        rule = IdentifierFormatRule("identifier_format", config)
        
        metadata = {
            "creators": [
                {"name": "Author", "orcid": "0000-0002-1825-0097"}
            ]
        }
        
        findings = rule.validate(metadata)
        assert len(findings) == 0
    
    def test_invalid_orcid(self):
        """Test invalid ORCID format."""
        config = RuleConfig(enabled=True, severity=RuleSeverity.WARNING)
        rule = IdentifierFormatRule("identifier_format", config)
        
        metadata = {
            "creators": [
                {"name": "Author", "orcid": "0000-0000-0000"}  # Too short
            ]
        }
        
        findings = rule.validate(metadata)
        assert len(findings) == 1
        assert "Invalid ORCID format" in findings[0].message


class TestControlledVocabularyRule:
    """Test cases for ControlledVocabularyRule."""
    
    def test_valid_language(self):
        """Test valid language code."""
        config = RuleConfig(enabled=True, severity=RuleSeverity.WARNING)
        rule = ControlledVocabularyRule("controlled_vocabulary", config)
        
        metadata = {"language": "en"}
        
        findings = rule.validate(metadata)
        assert len(findings) == 0
    
    def test_invalid_language(self):
        """Test invalid language code."""
        config = RuleConfig(enabled=True, severity=RuleSeverity.WARNING)
        rule = ControlledVocabularyRule("controlled_vocabulary", config)
        
        metadata = {"language": "invalid"}
        
        findings = rule.validate(metadata)
        assert len(findings) == 1
        assert "Unknown language code" in findings[0].message
    
    def test_valid_license(self):
        """Test valid license identifier."""
        config = RuleConfig(enabled=True, severity=RuleSeverity.WARNING)
        rule = ControlledVocabularyRule("controlled_vocabulary", config)
        
        metadata = {"license": "CC-BY-4.0"}
        
        findings = rule.validate(metadata)
        assert len(findings) == 0
    
    def test_invalid_license(self):
        """Test invalid license identifier."""
        config = RuleConfig(enabled=True, severity=RuleSeverity.WARNING)
        rule = ControlledVocabularyRule("controlled_vocabulary", config)
        
        metadata = {"license": "custom-license"}
        
        findings = rule.validate(metadata)
        assert len(findings) == 1
        assert "Unknown license identifier" in findings[0].message


class TestSemanticConsistencyRule:
    """Test cases for SemanticConsistencyRule."""
    
    def test_valid_date_order(self):
        """Test valid date ordering."""
        config = RuleConfig(enabled=True, severity=RuleSeverity.WARNING)
        rule = SemanticConsistencyRule("semantic_consistency", config)
        
        metadata = {
            "dates": [
                {"type": "created", "value": "2023-01-01T00:00:00Z"},
                {"type": "published", "value": "2023-02-01T00:00:00Z"}
            ]
        }
        
        findings = rule.validate(metadata)
        assert len(findings) == 0
    
    def test_invalid_date_order(self):
        """Test invalid date ordering."""
        config = RuleConfig(enabled=True, severity=RuleSeverity.WARNING)
        rule = SemanticConsistencyRule("semantic_consistency", config)
        
        metadata = {
            "dates": [
                {"type": "created", "value": "2023-02-01T00:00:00Z"},
                {"type": "published", "value": "2023-01-01T00:00:00Z"}  # Before created
            ]
        }
        
        findings = rule.validate(metadata)
        assert len(findings) == 1
        assert "Creation date is after publication date" in findings[0].message
    
    def test_valid_coordinates(self):
        """Test valid geographic coordinates."""
        config = RuleConfig(enabled=True, severity=RuleSeverity.WARNING)
        rule = SemanticConsistencyRule("semantic_consistency", config)
        
        metadata = {
            "spatial": {
                "latitude": 45.5,
                "longitude": -122.3
            }
        }
        
        findings = rule.validate(metadata)
        assert len(findings) == 0
    
    def test_invalid_coordinates(self):
        """Test invalid geographic coordinates."""
        config = RuleConfig(enabled=True, severity=RuleSeverity.WARNING)
        rule = SemanticConsistencyRule("semantic_consistency", config)
        
        metadata = {
            "spatial": {
                "latitude": 95.0,  # Invalid latitude
                "longitude": -200.0  # Invalid longitude
            }
        }
        
        findings = rule.validate(metadata)
        assert len(findings) == 2
        assert any("Latitude" in f.message for f in findings)
        assert any("Longitude" in f.message for f in findings)


class TestDescriptivenessRule:
    """Test cases for DescriptivenessRule."""
    
    def test_adequate_description(self):
        """Test adequate description length."""
        config = RuleConfig(
            enabled=True,
            severity=RuleSeverity.ADVISORY,
            parameters={"min_description_length": 50}
        )
        rule = DescriptivenessRule("descriptiveness", config)
        
        metadata = {
            "description": "This is a comprehensive dataset containing detailed information about climate patterns."
        }
        
        findings = rule.validate(metadata)
        assert len(findings) == 0
    
    def test_short_description(self):
        """Test short description."""
        config = RuleConfig(
            enabled=True,
            severity=RuleSeverity.ADVISORY,
            parameters={"min_description_length": 50}
        )
        rule = DescriptivenessRule("descriptiveness", config)
        
        metadata = {
            "description": "Short description."
        }
        
        findings = rule.validate(metadata)
        assert len(findings) == 1
        assert "shorter than recommended minimum" in findings[0].message
    
    def test_generic_description(self):
        """Test generic description."""
        config = RuleConfig(enabled=True, severity=RuleSeverity.ADVISORY)
        rule = DescriptivenessRule("descriptiveness", config)
        
        metadata = {
            "description": "data"
        }
        
        findings = rule.validate(metadata)
        assert len(findings) >= 1
        assert any("generic" in f.message for f in findings)
    
    def test_adequate_keywords(self):
        """Test adequate number of keywords."""
        config = RuleConfig(
            enabled=True,
            severity=RuleSeverity.ADVISORY,
            parameters={"min_keywords": 3}
        )
        rule = DescriptivenessRule("descriptiveness", config)
        
        metadata = {
            "subjects": ["climate", "temperature", "precipitation", "analysis"]
        }
        
        findings = rule.validate(metadata)
        # Should not complain about keyword count
        keyword_findings = [f for f in findings if "keywords" in f.message.lower()]
        assert len(keyword_findings) == 0
    
    def test_insufficient_keywords(self):
        """Test insufficient number of keywords."""
        config = RuleConfig(
            enabled=True,
            severity=RuleSeverity.ADVISORY,
            parameters={"min_keywords": 3}
        )
        rule = DescriptivenessRule("descriptiveness", config)
        
        metadata = {
            "subjects": ["climate"]
        }
        
        findings = rule.validate(metadata)
        assert len(findings) >= 1
        assert any("Fewer than" in f.message for f in findings)