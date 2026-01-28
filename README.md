# pyQuARC-lite

A lightweight, submission-time metadata quality assessment tool for research repositories, adapted from NASA's [pyQuARC](https://github.com/NASA-IMPACT/pyQuARC).

## Overview

pyQuARC-lite provides non-blocking metadata quality checks designed for integration into research repository submission workflows (e.g., Zenodo, DataCite). It focuses on essential validation rules while maintaining the transparency and explainability principles of the original pyQuARC framework.

## Key Features

- **Lightweight**: Streamlined for submission-time execution
- **Non-blocking**: Provides warnings and advisories without hard failures
- **Profile-based**: JSON configuration for rule customization
- **Standards-aligned**: Supports Zenodo/DataCite metadata schemas
- **Transparent**: Clear, explainable validation results
- **Extensible**: Easy to add custom rules and checks

## Quick Start

```bash
pip install pyquarc-lite
```

```python
from pyquarc_lite import MetadataValidator

# Load metadata (JSON, XML, or dict)
metadata = {
    "title": "My Research Dataset",
    "creators": [{"name": "Smith, John", "orcid": "0000-0000-0000-0000"}],
    "description": "A comprehensive dataset for...",
    # ... more metadata
}

# Validate with default profile
validator = MetadataValidator()
results = validator.validate(metadata)

# Print results
print(f"Status: {results['status']}")
for finding in results['findings']:
    print(f"{finding['severity']}: {finding['message']}")
```

## Validation Profiles

pyQuARC-lite uses JSON profiles to configure validation rules:

```json
{
  "profile_name": "zenodo_basic",
  "description": "Basic validation for Zenodo submissions",
  "rules": {
    "required_fields": {
      "enabled": true,
      "severity": "WARNING",
      "fields": ["title", "creators", "description"]
    },
    "identifier_format": {
      "enabled": true,
      "severity": "ADVISORY",
      "types": ["doi", "orcid", "ror"]
    }
  }
}
```

## Rule Categories

### Required Field Checks
- Essential metadata presence validation
- Configurable field requirements per profile

### Identifier Format Validation
- DOI format verification (10.xxxx/xxxxx)
- ORCID format validation (0000-0000-0000-0000)
- ROR ID format checking

### Controlled Vocabulary Alignment
- Subject classification validation
- License identifier verification
- Language code compliance

### Semantic Consistency
- Cross-field relationship validation
- Date range consistency
- Geographic coordinate validation

### Descriptiveness Thresholds
- Minimum description length
- Title informativeness
- Keyword adequacy

## Output Format

```json
{
  "status": "PASS_WITH_WARNINGS",
  "profile": "zenodo_basic",
  "timestamp": "2026-01-28T10:30:00Z",
  "summary": {
    "total_checks": 15,
    "passed": 12,
    "warnings": 2,
    "advisories": 1,
    "errors": 0
  },
  "findings": [
    {
      "rule_id": "description_length",
      "severity": "WARNING",
      "message": "Description is shorter than recommended minimum (50 characters)",
      "field": "description",
      "suggestion": "Consider expanding the description to provide more context"
    }
  ]
}
```

## Integration Examples

### GitHub Actions
```yaml
- name: Validate Metadata
  uses: pyquarc-lite/github-action@v1
  with:
    metadata-file: 'metadata.json'
    profile: 'zenodo_basic'
    fail-on-error: false
```

### Zenodo Integration
```python
# Pre-submission hook
def validate_before_submit(metadata):
    validator = MetadataValidator(profile='zenodo_complete')
    results = validator.validate(metadata)
    
    # Log warnings but don't block submission
    if results['summary']['warnings'] > 0:
        log_warnings(results['findings'])
    
    return results
```

## Differences from pyQuARC

| Feature | pyQuARC | pyQuARC-lite |
|---------|---------|--------------|
| Scope | Comprehensive CMR validation | Lightweight submission checks |
| Execution | Post-ingestion analysis | Pre-submission validation |
| Blocking | Can block workflows | Non-blocking by default |
| Target | NASA Earth observation data | General research repositories |
| Complexity | Full-featured | Streamlined essentials |

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT License - see [LICENSE](LICENSE) for details.

## Acknowledgments

This project is adapted from [pyQuARC](https://github.com/NASA-IMPACT/pyQuARC) developed by NASA-IMPACT. We thank the original authors and the ARC team for their foundational work in metadata quality assessment.