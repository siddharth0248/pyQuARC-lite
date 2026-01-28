#!/usr/bin/env python3
"""
Example of validating Zenodo metadata using pyQuARC-lite.
"""

import re
import sys
import requests
from typing import Dict, Any, Optional
from pyquarc_lite import MetadataValidator


def extract_zenodo_id(zenodo_url: str) -> Optional[str]:
    """
    Extract Zenodo record ID from various URL formats.
    
    Supports:
    - https://zenodo.org/record/1234567
    - https://zenodo.org/records/1234567
    - https://doi.org/10.5281/zenodo.1234567
    - 10.5281/zenodo.1234567
    """
    patterns = [
        r'zenodo\.org/records?/(\d+)',
        r'doi\.org/10\.5281/zenodo\.(\d+)',
        r'10\.5281/zenodo\.(\d+)',
        r'^(\d+)$'  # Just the ID
    ]
    
    for pattern in patterns:
        match = re.search(pattern, zenodo_url)
        if match:
            return match.group(1)
    
    return None


def fetch_zenodo_metadata(record_id: str) -> Dict[str, Any]:
    """
    Fetch metadata from Zenodo API.
    
    Args:
        record_id: Zenodo record ID
        
    Returns:
        Metadata dictionary
    """
    api_url = f"https://zenodo.org/api/records/{record_id}"
    
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        
        data = response.json()
        return transform_zenodo_metadata(data)
        
    except requests.RequestException as e:
        raise Exception(f"Failed to fetch Zenodo metadata: {e}")


def transform_zenodo_metadata(zenodo_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Transform Zenodo API response to pyQuARC-lite format.
    
    Args:
        zenodo_data: Raw Zenodo API response
        
    Returns:
        Transformed metadata for validation
    """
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
    
    metadata = zenodo_data.get('metadata', {})
    
    # Transform creators
    creators = []
    for creator in metadata.get('creators', []):
        creator_data = {
            'name': creator.get('name', ''),
            'affiliation': creator.get('affiliation', '')
        }
        if 'orcid' in creator:
            creator_data['orcid'] = creator['orcid']
        creators.append(creator_data)
    
    # Transform identifiers
    identifiers = []
    if 'doi' in metadata:
        identifiers.append({
            'type': 'doi',
            'value': metadata['doi']
        })
    
    # Transform dates
    dates = []
    if 'publication_date' in metadata:
        dates.append({
            'type': 'published',
            'value': metadata['publication_date'] + 'T00:00:00Z'
        })
    
    # Build transformed metadata
    transformed = {
        'title': metadata.get('title', ''),
        'creators': creators,
        'description': metadata.get('description', ''),
        'subjects': _parse_keywords(metadata.get('keywords', [])),
        'identifiers': identifiers,
        'dates': dates,
        'language': metadata.get('language', 'en'),
        'resource_type': metadata.get('resource_type', {}).get('type', ''),
        'version': metadata.get('version', ''),
        'license': metadata.get('license', {}).get('id', '') if metadata.get('license') else ''
    }
    
    # Add related identifiers
    related_identifiers = metadata.get('related_identifiers', [])
    if related_identifiers:
        transformed['related_identifiers'] = related_identifiers
    
    # Add funding information
    grants = metadata.get('grants', [])
    if grants:
        transformed['funding'] = grants
    
    # Add DataCite-specific fields
    publication_date = metadata.get('publication_date', '')
    if publication_date:
        transformed['publication_year'] = publication_date.split('-')[0]
    
    transformed['publisher'] = metadata.get('publisher', 'Zenodo')  # Default to Zenodo
    
    return transformed


def validate_zenodo_record(zenodo_url: str, profile: str = "zenodo_complete") -> Dict[str, Any]:
    """
    Validate a Zenodo record using pyQuARC-lite.
    
    Args:
        zenodo_url: Zenodo URL or record ID
        profile: Validation profile to use
        
    Returns:
        Validation results
    """
    # Extract record ID
    record_id = extract_zenodo_id(zenodo_url)
    if not record_id:
        raise ValueError(f"Could not extract Zenodo record ID from: {zenodo_url}")
    
    print(f"Fetching metadata for Zenodo record: {record_id}")
    
    # Fetch and transform metadata
    metadata = fetch_zenodo_metadata(record_id)
    
    print(f"Validating with profile: {profile}")
    
    # Validate using pyQuARC-lite
    validator = MetadataValidator(profile=profile)
    results = validator.validate(metadata)
    
    return {
        'zenodo_id': record_id,
        'zenodo_url': f"https://zenodo.org/records/{record_id}",
        'metadata': metadata,
        'validation_results': results
    }


def print_validation_report(results: Dict[str, Any]):
    """Print a formatted validation report."""
    validation = results['validation_results']
    
    print(f"\n{'='*60}")
    print(f"Zenodo Validation Report")
    print(f"{'='*60}")
    print(f"Record: {results['zenodo_url']}")
    print(f"Title: {results['metadata'].get('title', 'N/A')}")
    print(f"Status: {validation.status}")
    print(f"Profile: {validation.profile}")
    print(f"Timestamp: {validation.timestamp}")
    print()
    
    print("Summary:")
    print(f"  Total checks: {validation.summary.total_checks}")
    print(f"  Passed: {validation.summary.passed}")
    print(f"  Errors: {validation.summary.errors}")
    print(f"  Warnings: {validation.summary.warnings}")
    print(f"  Advisories: {validation.summary.advisories}")
    print()
    
    if validation.findings:
        print("Findings:")
        for finding in validation.findings:
            print(f"  [{finding.severity}] {finding.message}")
            if finding.field:
                print(f"    Field: {finding.field}")
            if finding.suggestion:
                print(f"    Suggestion: {finding.suggestion}")
            print()
    else:
        print("✅ No issues found!")


def main():
    """Main function for command-line usage."""
    if len(sys.argv) < 2:
        print("Usage: python zenodo_validation.py <zenodo_url_or_id> [profile]")
        print("\nExamples:")
        print("  python zenodo_validation.py https://zenodo.org/records/1234567")
        print("  python zenodo_validation.py 1234567 zenodo_basic")
        print("  python zenodo_validation.py 10.5281/zenodo.1234567")
        sys.exit(1)
    
    zenodo_url = sys.argv[1]
    profile = sys.argv[2] if len(sys.argv) > 2 else "zenodo_complete"
    
    try:
        results = validate_zenodo_record(zenodo_url, profile)
        print_validation_report(results)
        
        # Exit with appropriate code
        validation_status = results['validation_results'].status
        if validation_status == "FAIL":
            sys.exit(1)
        else:
            sys.exit(0)
            
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()