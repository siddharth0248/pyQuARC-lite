# Validation Profiles

pyQuARC-lite uses JSON-based profiles to configure validation rules and their behavior. This document describes the available profiles and how to create custom ones.

## Built-in Profiles

### zenodo_basic

Basic validation suitable for most Zenodo submissions.

**Rules:**
- Required fields: title, creators, description (WARNING)
- Identifier format validation (ADVISORY)
- Controlled vocabulary checks (ADVISORY)
- Basic descriptiveness checks (ADVISORY)

**Use case:** Quick validation for standard dataset submissions.

### zenodo_complete

Comprehensive validation for high-quality Zenodo submissions.

**Rules:**
- Required fields: title, creators, description, subjects, license (WARNING)
- Identifier format validation (WARNING)
- Controlled vocabulary checks (WARNING)
- Semantic consistency validation (WARNING)
- Enhanced descriptiveness checks (ADVISORY)

**Use case:** Thorough validation for publication-ready datasets.

### datacite

DataCite metadata standard validation.

**Rules:**
- Required fields: title, creators, publisher, publication_year, resource_type (ERROR)
- DOI format validation (ERROR)
- Controlled vocabulary checks (WARNING)
- Semantic consistency validation (WARNING)

**Use case:** DataCite DOI registration and compliance.

### minimal

Minimal validation with essential checks only.

**Rules:**
- Required fields: title (WARNING)
- Basic identifier format validation (ADVISORY)

**Use case:** Lightweight validation for development or testing.

## Profile Structure

```json
{
  "profile_name": "my_profile",
  "description": "Custom validation profile",
  "version": "1.0",
  "metadata_schema": "custom",
  "rules": {
    "rule_id": {
      "enabled": true,
      "severity": "WARNING",
      "parameters": {
        "param1": "value1",
        "param2": ["value2", "value3"]
      }
    }
  }
}
```

### Profile Fields

- `profile_name`: Unique identifier for the profile
- `description`: Human-readable description
- `version`: Profile version (semantic versioning recommended)
- `metadata_schema`: Target metadata schema (optional)
- `rules`: Dictionary of rule configurations

### Rule Configuration

- `enabled`: Whether the rule is active (boolean)
- `severity`: Severity level ("ERROR", "WARNING", "ADVISORY")
- `parameters`: Rule-specific parameters (optional)

## Severity Levels

### ERROR
- Indicates critical issues that prevent successful processing
- Causes validation status to be "FAIL"
- Should be used sparingly for truly blocking issues

### WARNING
- Indicates important issues that should be addressed
- Causes validation status to be "PASS_WITH_WARNINGS"
- Suitable for missing required fields or format violations

### ADVISORY
- Indicates suggestions for improvement
- Causes validation status to be "PASS_WITH_ADVISORIES"
- Used for quality recommendations and best practices

## Creating Custom Profiles

### Method 1: JSON File

Create a JSON file in the `profiles/` directory:

```json
{
  "profile_name": "my_custom_profile",
  "description": "Custom profile for my repository",
  "version": "1.0",
  "rules": {
    "required_fields": {
      "enabled": true,
      "severity": "ERROR",
      "parameters": {
        "fields": ["title", "creators", "description", "doi"]
      }
    },
    "identifier_format": {
      "enabled": true,
      "severity": "WARNING"
    },
    "descriptiveness": {
      "enabled": true,
      "severity": "ADVISORY",
      "parameters": {
        "min_description_length": 100,
        "min_keywords": 5
      }
    }
  }
}
```

### Method 2: Programmatic Creation

```python
from pyquarc_lite.models import ValidationProfile, RuleConfig, RuleSeverity

profile = ValidationProfile(
    profile_name="my_custom_profile",
    description="Custom profile for my repository",
    rules={
        "required_fields": RuleConfig(
            enabled=True,
            severity=RuleSeverity.ERROR,
            parameters={"fields": ["title", "creators", "doi"]}
        ),
        "identifier_format": RuleConfig(
            enabled=True,
            severity=RuleSeverity.WARNING
        )
    }
)

# Save the profile
from pyquarc_lite.profiles import ProfileManager
manager = ProfileManager()
manager.save_profile(profile)
```

## Rule Parameters

### required_fields
- `fields`: List of required field names (dot notation supported)

Example:
```json
{
  "fields": ["title", "creators.0.name", "description"]
}
```

### identifier_format
- `types`: List of identifier types to validate

Example:
```json
{
  "types": ["doi", "orcid", "ror"]
}
```

### descriptiveness
- `min_description_length`: Minimum description length in characters
- `min_title_length`: Minimum title length in characters
- `min_keywords`: Minimum number of keywords/subjects

Example:
```json
{
  "min_description_length": 100,
  "min_title_length": 20,
  "min_keywords": 5
}
```

## Profile Selection

### Command Line
```bash
pyquarc-lite metadata.json --profile zenodo_complete
```

### Python API
```python
validator = MetadataValidator(profile="zenodo_complete")
# or
validator.set_profile("zenodo_complete")
```

## Best Practices

1. **Start with built-in profiles** and customize as needed
2. **Use ERROR severity sparingly** - only for truly blocking issues
3. **Provide clear descriptions** for custom profiles
4. **Version your profiles** to track changes
5. **Test profiles thoroughly** with representative metadata
6. **Document custom rules** and their parameters
7. **Consider backward compatibility** when updating profiles

## Profile Inheritance

Currently, profiles don't support inheritance, but you can create variations by copying and modifying existing profiles:

```python
# Load existing profile
base_profile = manager.load_profile("zenodo_basic")

# Modify rules
base_profile.rules["required_fields"].severity = RuleSeverity.ERROR
base_profile.profile_name = "zenodo_strict"
base_profile.description = "Strict version of zenodo_basic"

# Save as new profile
manager.save_profile(base_profile)
```