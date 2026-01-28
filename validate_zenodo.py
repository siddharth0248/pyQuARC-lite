#!/usr/bin/env python3
"""
Quick Zenodo validation script for immediate use.
"""

import re
import sys
import requests
import json
from typing import Dict, Any, Optional

# Add src to path for local imports
sys.path.insert(0, 'src')
from pyquarc_lite import MetadataValidator


def validate_zenodo_url(zenodo_url: str, profile: str = "zenodo_complete"):
    """Validate a Zenodo record from URL."""
    
    def _parse_keywords(keywords_list):
        """Parse keywords that might be comma-separated strings."""
        parsed_keywords = []
        for item in keywords_list:
            if isinstance(item, str):
                # Split by comma and clean up whitespace
                split_keywords = [kw.strip() for kw in item.split(',') if kw.strip()]
                parsed_keywords.extend(split_keywords)
            else:
                parsed_keywords.append(item)
        return parsed_keywords
    
    # Extract record ID
    patterns = [
        r'zenodo\.org/records?/(\d+)',
        r'doi\.org/10\.5281/zenodo\.(\d+)',
        r'10\.5281/zenodo\.(\d+)',
        r'^(\d+)$'
    ]
    
    record_id = None
    for pattern in patterns:
        match = re.search(pattern, zenodo_url)
        if match:
            record_id = match.group(1)
            break
    
    if not record_id:
        print(f"❌ Could not extract Zenodo record ID from: {zenodo_url}")
        return
    
    print(f"🔍 Fetching Zenodo record: {record_id}")
    
    # Fetch metadata from Zenodo API
    api_url = f"https://zenodo.org/api/records/{record_id}"
    
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        zenodo_data = response.json()
    except Exception as e:
        print(f"❌ Failed to fetch metadata: {e}")
        return
    
    # Transform metadata
    metadata = zenodo_data.get('metadata', {})
    
    # Simple transformation for validation
    # Handle license format conversion (Zenodo uses lowercase, we expect uppercase)
    license_id = metadata.get('license', {}).get('id', '') if metadata.get('license') else ''
    if license_id == 'cc-by-4.0':
        license_id = 'CC-BY-4.0'  # Convert to standard format
    
    # Extract publication year from publication_date
    publication_date = metadata.get('publication_date', '')
    publication_year = publication_date.split('-')[0] if publication_date else ''
    
    transformed_metadata = {
        'title': metadata.get('title', ''),
        'creators': [
            {
                'name': creator.get('name', ''),
                'orcid': creator.get('orcid', ''),
                'affiliation': creator.get('affiliation', '')
            }
            for creator in metadata.get('creators', [])
        ],
        'description': metadata.get('description', ''),
        'subjects': _parse_keywords(metadata.get('keywords', [])) + metadata.get('subjects', []),  # Combine both
        'license': license_id,
        'language': metadata.get('language', 'en'),
        'resource_type': metadata.get('resource_type', {}).get('type', ''),
        'version': metadata.get('version', ''),
        'publisher': metadata.get('publisher', 'Zenodo'),  # Default to Zenodo if not specified
        'publication_year': publication_year,
        'identifiers': [
            {'type': 'doi', 'value': metadata['doi']}
        ] if 'doi' in metadata else [],
        'dates': [
            {'type': 'published', 'value': metadata['publication_date'] + 'T00:00:00Z'}
        ] if 'publication_date' in metadata else []
    }
    
    print(f"📋 Validating with profile: {profile}")
    
    # Validate
    validator = MetadataValidator(profile=profile)
    results = validator.validate(transformed_metadata)
    
    # Print results
    print(f"\n{'='*50}")
    print(f"🎯 Validation Results")
    print(f"{'='*50}")
    print(f"Record: https://zenodo.org/records/{record_id}")
    print(f"Title: {transformed_metadata.get('title', 'N/A')[:60]}...")
    print(f"Status: {results.status}")
    print(f"Profile: {results.profile}")
    print()
    
    print("📊 Summary:")
    print(f"  ✅ Passed: {results.summary.passed}")
    print(f"  ⚠️  Warnings: {results.summary.warnings}")
    print(f"  💡 Advisories: {results.summary.advisories}")
    print(f"  ❌ Errors: {results.summary.errors}")
    print()
    
    if results.findings:
        print("🔍 Findings:")
        for finding in results.findings:
            icon = "❌" if finding.severity == "ERROR" else "⚠️" if finding.severity == "WARNING" else "💡"
            print(f"  {icon} [{finding.severity}] {finding.message}")
            if finding.field:
                print(f"     Field: {finding.field}")
            if finding.suggestion:
                print(f"     💭 {finding.suggestion}")
            print()
    else:
        print("🎉 No issues found! Excellent metadata quality.")
    
    return results


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python validate_zenodo.py <zenodo_url> [profile]")
        print("Example: python validate_zenodo.py https://zenodo.org/records/1234567 datacite")
        sys.exit(1)
    
    profile = sys.argv[2] if len(sys.argv) > 2 else "zenodo_complete"
    validate_zenodo_url(sys.argv[1], profile)