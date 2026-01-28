"""
Command-line interface for pyQuARC-lite.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict
from .validator import MetadataValidator


def load_metadata(file_path: str) -> Dict[str, Any]:
    """Load metadata from file."""
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"Metadata file not found: {file_path}")
    
    with open(path, 'r', encoding='utf-8') as f:
        if path.suffix.lower() == '.json':
            return json.load(f)
        else:
            # Try to parse as JSON anyway
            content = f.read()
            return json.loads(content)


def format_output(results: Any, format_type: str) -> str:
    """Format validation results for output."""
    if format_type == "json":
        return json.dumps(results.dict(), indent=2, default=str)
    
    elif format_type == "summary":
        output = []
        output.append(f"Status: {results.status}")
        output.append(f"Profile: {results.profile}")
        output.append(f"Checks: {results.summary.total_checks}")
        output.append(f"Passed: {results.summary.passed}")
        
        if results.summary.errors > 0:
            output.append(f"Errors: {results.summary.errors}")
        if results.summary.warnings > 0:
            output.append(f"Warnings: {results.summary.warnings}")
        if results.summary.advisories > 0:
            output.append(f"Advisories: {results.summary.advisories}")
        
        return "\n".join(output)
    
    elif format_type == "detailed":
        output = []
        output.append(f"Validation Results")
        output.append(f"Status: {results.status}")
        output.append(f"Profile: {results.profile}")
        output.append(f"Timestamp: {results.timestamp}")
        output.append("")
        
        output.append("Summary:")
        output.append(f"  Total checks: {results.summary.total_checks}")
        output.append(f"  Passed: {results.summary.passed}")
        output.append(f"  Errors: {results.summary.errors}")
        output.append(f"  Warnings: {results.summary.warnings}")
        output.append(f"  Advisories: {results.summary.advisories}")
        output.append("")
        
        if results.findings:
            output.append("Findings:")
            for finding in results.findings:
                output.append(f"  [{finding.severity}] {finding.message}")
                if finding.field:
                    output.append(f"    Field: {finding.field}")
                if finding.suggestion:
                    output.append(f"    Suggestion: {finding.suggestion}")
                output.append("")
        
        return "\n".join(output)
    
    else:
        raise ValueError(f"Unknown output format: {format_type}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="pyQuARC-lite: Lightweight metadata quality assessment"
    )
    
    parser.add_argument(
        "metadata_file",
        help="Path to metadata file (JSON format)"
    )
    
    parser.add_argument(
        "--profile", "-p",
        default="zenodo_basic",
        help="Validation profile to use (default: zenodo_basic)"
    )
    
    parser.add_argument(
        "--output", "-o",
        choices=["json", "summary", "detailed"],
        default="detailed",
        help="Output format (default: detailed)"
    )
    
    parser.add_argument(
        "--list-profiles",
        action="store_true",
        help="List available validation profiles"
    )
    
    parser.add_argument(
        "--profile-info",
        action="store_true",
        help="Show information about the selected profile"
    )
    
    parser.add_argument(
        "--fail-on-warnings",
        action="store_true",
        help="Exit with error code if warnings are found"
    )
    
    args = parser.parse_args()
    
    try:
        validator = MetadataValidator(profile=args.profile)
        
        if args.list_profiles:
            profiles = validator.list_available_profiles()
            print("Available profiles:")
            for profile in profiles:
                print(f"  - {profile}")
            return 0
        
        if args.profile_info:
            info = validator.get_profile_info()
            print(f"Profile: {info['name']}")
            print(f"Description: {info['description']}")
            print(f"Version: {info['version']}")
            print("\nRules:")
            for rule_id, rule_info in info['rules'].items():
                status = "enabled" if rule_info['enabled'] else "disabled"
                print(f"  - {rule_id}: {status} ({rule_info['severity']})")
            return 0
        
        # Load and validate metadata
        metadata = load_metadata(args.metadata_file)
        results = validator.validate(metadata)
        
        # Output results
        output = format_output(results, args.output)
        print(output)
        
        # Determine exit code
        if results.status == "FAIL":
            return 1
        elif args.fail_on_warnings and results.summary.warnings > 0:
            return 1
        else:
            return 0
    
    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())