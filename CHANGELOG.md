# Changelog

All notable changes to pyQuARC-lite will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-01-28

### Added
- Initial release of pyQuARC-lite
- Core validation framework with rule-based architecture
- Five built-in validation rules:
  - Required fields validation
  - Identifier format validation (DOI, ORCID, ROR)
  - Controlled vocabulary alignment
  - Semantic consistency checks
  - Descriptiveness assessment
- Four pre-configured validation profiles:
  - `zenodo_basic` - Basic Zenodo submission validation
  - `zenodo_complete` - Comprehensive Zenodo validation
  - `datacite` - DataCite metadata validation
  - `minimal` - Minimal validation checks
- Command-line interface with multiple output formats
- JSON-based profile configuration system
- Non-blocking validation with WARNING/ADVISORY severities
- Comprehensive test suite with >90% coverage
- GitHub Actions CI/CD pipeline
- Detailed documentation and examples

### Features
- Lightweight, submission-time metadata validation
- Profile-based rule configuration
- Structured JSON output format
- Extensible rule system
- Support for Zenodo/DataCite metadata schemas
- Clear, actionable validation messages
- Python 3.8+ compatibility