# API Reference

## MetadataValidator

The main class for validating metadata.

### Constructor

```python
MetadataValidator(profile: str = "zenodo_basic", profile_manager: Optional[ProfileManager] = None)
```

**Parameters:**
- `profile`: Name of the validation profile to use
- `profile_manager`: Custom profile manager (optional)

### Methods

#### validate(metadata)

Validate metadata against the loaded profile.

```python
def validate(self, metadata: Union[Dict[str, Any], str]) -> ValidationResult
```

**Parameters:**
- `metadata`: Metadata to validate (dict or JSON string)

**Returns:**
- `ValidationResult`: Complete validation results

#### set_profile(profile_name)

Change the validation profile.

```python
def set_profile(self, profile_name: str)
```

#### list_available_profiles()

List available validation profiles.

```python
def list_available_profiles(self) -> List[str]
```

#### get_profile_info()

Get information about the current profile.

```python
def get_profile_info(self) -> Dict[str, Any]
```

## ValidationResult

Container for validation results.

### Attributes

- `status`: Overall validation status ("PASS", "PASS_WITH_WARNINGS", "PASS_WITH_ADVISORIES", "FAIL")
- `profile`: Name of the validation profile used
- `timestamp`: Validation timestamp
- `summary`: ValidationSummary with statistics
- `findings`: List of Finding objects
- `metadata_hash`: Hash of the validated metadata

## Finding

Individual validation finding.

### Attributes

- `rule_id`: Unique identifier for the rule
- `severity`: Severity level (ERROR, WARNING, ADVISORY)
- `message`: Human-readable description
- `field`: Metadata field that triggered the finding (optional)
- `suggestion`: Suggested improvement (optional)
- `details`: Additional context (optional)

## ProfileManager

Manages validation profiles.

### Constructor

```python
ProfileManager(profile_dir: Optional[str] = None)
```

### Methods

#### load_profile(profile_name)

Load a validation profile.

```python
def load_profile(self, profile_name: str) -> ValidationProfile
```

#### list_profiles()

List available profile names.

```python
def list_profiles(self) -> List[str]
```

#### save_profile(profile, overwrite)

Save a validation profile to file.

```python
def save_profile(self, profile: ValidationProfile, overwrite: bool = False)
```

## BaseRule

Base class for validation rules.

### Constructor

```python
BaseRule(rule_id: str, config: RuleConfig)
```

### Methods

#### validate(metadata)

Validate metadata against this rule (abstract method).

```python
def validate(self, metadata: Dict[str, Any]) -> List[Finding]
```

#### create_finding(message, field, suggestion, details)

Create a finding for this rule.

```python
def create_finding(
    self,
    message: str,
    field: Optional[str] = None,
    suggestion: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None
) -> Finding
```

## Built-in Rules

### RequiredFieldsRule

Validates that required metadata fields are present and non-empty.

**Parameters:**
- `fields`: List of required field names

### IdentifierFormatRule

Validates format of identifiers like DOI, ORCID, ROR.

**Supported formats:**
- DOI: `10.xxxx/xxxxx`
- ORCID: `0000-0000-0000-0000`
- ROR: `https://ror.org/0xxxxxxx`

### ControlledVocabularyRule

Validates values against controlled vocabularies.

**Supported vocabularies:**
- Language codes (ISO 639-1)
- License identifiers
- Resource types
- Date types

### SemanticConsistencyRule

Validates semantic consistency across metadata fields.

**Checks:**
- Date ordering (created < published)
- Geographic coordinate bounds
- Creator/contributor consistency

### DescriptivenessRule

Validates descriptiveness and informativeness of metadata.

**Parameters:**
- `min_description_length`: Minimum description length
- `min_title_length`: Minimum title length
- `min_keywords`: Minimum number of keywords

**Checks:**
- Description length and quality
- Title informativeness
- Keyword adequacy