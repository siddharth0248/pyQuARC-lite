#!/usr/bin/env python3
"""
Basic usage example for pyQuARC-lite.
"""

import json
from pyquarc_lite import MetadataValidator

def main():
    # Sample metadata
    metadata = {
        "title": "My Research Dataset",
        "creators": [
            {
                "name": "Researcher, Jane",
                "orcid": "0000-0000-0000-0000"
            }
        ],
        "description": "A comprehensive dataset for climate research.",
        "subjects": ["climate", "research"],
        "license": "CC-BY-4.0"
    }
    
    # Create validator with default profile
    validator = MetadataValidator()
    
    print("Available profiles:")
    for profile in validator.list_available_profiles():
        print(f"  - {profile}")
    print()
    
    # Validate metadata
    print("Validating metadata...")
    results = validator.validate(metadata)
    
    # Print results
    print(f"Status: {results.status}")
    print(f"Profile: {results.profile}")
    print(f"Total checks: {results.summary.total_checks}")
    print(f"Passed: {results.summary.passed}")
    print(f"Warnings: {results.summary.warnings}")
    print(f"Advisories: {results.summary.advisories}")
    print()
    
    if results.findings:
        print("Findings:")
        for finding in results.findings:
            print(f"  [{finding.severity}] {finding.message}")
            if finding.field:
                print(f"    Field: {finding.field}")
            if finding.suggestion:
                print(f"    Suggestion: {finding.suggestion}")
            print()
    
    # Try different profile
    print("Switching to 'zenodo_complete' profile...")
    validator.set_profile("zenodo_complete")
    results = validator.validate(metadata)
    
    print(f"Status: {results.status}")
    print(f"Warnings: {results.summary.warnings}")
    print(f"Advisories: {results.summary.advisories}")


if __name__ == "__main__":
    main()