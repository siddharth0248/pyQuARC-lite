# pyQuARC-lite Architecture

This document describes the architecture and design principles of pyQuARC-lite.

## Overview

pyQuARC-lite is designed as a lightweight, modular metadata validation framework that prioritizes simplicity, extensibility, and transparency.

## Core Principles

1. **Lightweight**: Minimal dependencies and fast execution
2. **Non-blocking**: Warnings and advisories instead of hard failures
3. **Transparent**: Clear, explainable validation results
4. **Extensible**: Easy to add custom rules and profiles
5. **Profile-based**: Configurable validation behavior

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    pyQuARC-lite                             │
├─────────────────────────────────────────────────────────────┤
│  CLI Interface          │  Python API                       │
│  (cli.py)              │  (MetadataValidator)               │
├─────────────────────────────────────────────────────────────┤
│                 Validation Engine                           │
│                 (validator.py)                              │
├─────────────────────────────────────────────────────────────┤
│  Profile Manager        │  Rule Registry                    │
│  (profiles/)           │  (rules/registry.py)              │
├─────────────────────────────────────────────────────────────┤
│                    Validation Rules                         │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐           │
│  │ Required    │ │ Identifier  │ │ Controlled  │ ...       │
│  │ Fields      │ │ Format      │ │ Vocabulary  │           │
│  └─────────────┘ └─────────────┘ └─────────────┘           │
├─────────────────────────────────────────────────────────────┤
│                    Data Models                              │
│  (ValidationResult, Finding, RuleConfig, etc.)             │
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Validation Engine (`validator.py`)

**Responsibilities:**
- Orchestrate validation process
- Load and apply profiles
- Coordinate rule execution
- Generate validation results

**Key Methods:**
- `validate()`: Main validation entry point
- `set_profile()`: Change validation profile
- `list_available_profiles()`: Profile discovery

### 2. Rule System (`rules/`)

**Base Rule (`base.py`):**
- Abstract base class for all rules
- Common utilities (nested value access, empty value checking)
- Finding creation helpers

**Rule Registry (`registry.py`):**
- Central registry for all validation rules
- Rule discovery and instantiation
- Extensibility point for custom rules

**Built-in Rules:**
- `RequiredFieldsRule`: Validates presence of required fields
- `IdentifierFormatRule`: Validates identifier formats (DOI, ORCID, etc.)
- `ControlledVocabularyRule`: Validates against controlled vocabularies
- `SemanticConsistencyRule`: Cross-field consistency validation
- `DescriptivenessRule`: Content quality assessment

### 3. Profile System (`profiles/`)

**Profile Manager (`manager.py`):**
- Load and manage validation profiles
- Built-in profile definitions
- File-based profile storage
- Profile validation and caching

**Profile Structure:**
- JSON-based configuration
- Rule enable/disable flags
- Severity level configuration
- Rule-specific parameters

### 4. Data Models (`models.py`)

**Core Models:**
- `ValidationResult`: Complete validation output
- `Finding`: Individual validation issue
- `ValidationSummary`: Statistical summary
- `RuleConfig`: Rule configuration
- `ValidationProfile`: Profile definition

**Design Patterns:**
- Pydantic models for validation and serialization
- Immutable result objects
- Type-safe interfaces

### 5. CLI Interface (`cli.py`)

**Features:**
- Multiple output formats (JSON, summary, detailed)
- Profile selection and information
- Batch processing support
- Integration-friendly exit codes

## Data Flow

```
Input Metadata
      ↓
JSON Parsing & Validation
      ↓
Profile Loading
      ↓
Rule Discovery & Instantiation
      ↓
Rule Execution (parallel)
      ↓
Finding Collection & Aggregation
      ↓
Result Generation
      ↓
Output Formatting
```

## Extensibility Points

### 1. Custom Rules

```python
class CustomRule(BaseRule):
    def validate(self, metadata):
        # Custom validation logic
        return findings

# Register the rule
registry.register("custom_rule", CustomRule)
```

### 2. Custom Profiles

```json
{
  "profile_name": "custom",
  "description": "Custom validation profile",
  "rules": {
    "custom_rule": {
      "enabled": true,
      "severity": "WARNING",
      "parameters": {"param": "value"}
    }
  }
}
```

### 3. Custom Output Formats

```python
def custom_formatter(results):
    # Custom formatting logic
    return formatted_output
```

## Error Handling

### Validation Errors
- JSON parsing errors → ERROR finding
- Rule execution errors → ERROR finding
- Missing profiles → KeyError exception
- Invalid configurations → Validation error

### Graceful Degradation
- Unknown rules → WARNING finding
- Missing rule parameters → Default values
- Invalid metadata fields → Skip validation

## Performance Considerations

### Optimization Strategies
1. **Lazy Loading**: Profiles and rules loaded on demand
2. **Caching**: Profile and rule instance caching
3. **Early Exit**: Skip disabled rules immediately
4. **Minimal Dependencies**: Reduce import overhead

### Scalability
- **Stateless Design**: No shared state between validations
- **Memory Efficient**: Minimal object retention
- **Fast Execution**: Optimized for submission-time use

## Security Considerations

### Input Validation
- JSON schema validation for profiles
- Metadata sanitization
- Path traversal prevention

### Safe Execution
- No code execution from configuration
- Sandboxed rule execution
- Input size limits

## Testing Strategy

### Unit Tests
- Individual rule testing
- Profile manager testing
- Validator component testing
- Model validation testing

### Integration Tests
- End-to-end validation workflows
- CLI interface testing
- Profile loading and switching
- Error handling scenarios

### Property-Based Testing
- Metadata structure variations
- Profile configuration combinations
- Rule parameter ranges

## Deployment Patterns

### Standalone Usage
```python
from pyquarc_lite import MetadataValidator
validator = MetadataValidator()
results = validator.validate(metadata)
```

### Repository Integration
```python
class SubmissionValidator:
    def __init__(self):
        self.validator = MetadataValidator(profile="zenodo_complete")
    
    def validate_submission(self, metadata):
        return self.validator.validate(metadata)
```

### API Service
```python
from flask import Flask, request, jsonify
app = Flask(__name__)
validator = MetadataValidator()

@app.route('/validate', methods=['POST'])
def validate_metadata():
    results = validator.validate(request.json)
    return jsonify(results.dict())
```

## Future Architecture Considerations

### Potential Enhancements
1. **Plugin System**: Dynamic rule loading
2. **Async Validation**: Non-blocking rule execution
3. **Caching Layer**: Result caching for repeated validations
4. **Metrics Collection**: Validation statistics and monitoring
5. **Rule Dependencies**: Inter-rule relationships and ordering

### Backward Compatibility
- Stable API contracts
- Profile format versioning
- Graceful deprecation paths
- Migration utilities

This architecture provides a solid foundation for metadata validation while maintaining flexibility for future enhancements and customizations.