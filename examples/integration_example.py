#!/usr/bin/env python3
"""
Example of integrating pyQuARC-lite into a repository submission workflow.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from pyquarc_lite import MetadataValidator


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RepositorySubmissionValidator:
    """Example integration class for repository submissions."""
    
    def __init__(self, profile: str = "zenodo_complete"):
        """Initialize the submission validator."""
        self.validator = MetadataValidator(profile=profile)
        self.profile = profile
    
    def validate_submission(
        self, 
        metadata: Dict[str, Any], 
        strict_mode: bool = False
    ) -> Dict[str, Any]:
        """
        Validate a repository submission.
        
        Args:
            metadata: The submission metadata
            strict_mode: Whether to treat warnings as errors
            
        Returns:
            Validation report with recommendations
        """
        logger.info(f"Validating submission with profile: {self.profile}")
        
        # Run validation
        results = self.validator.validate(metadata)
        
        # Determine if submission should be accepted
        should_accept = self._should_accept_submission(results, strict_mode)
        
        # Generate report
        report = {
            "accepted": should_accept,
            "validation_status": results.status,
            "profile_used": results.profile,
            "timestamp": results.timestamp.isoformat(),
            "summary": {
                "total_checks": results.summary.total_checks,
                "passed": results.summary.passed,
                "errors": results.summary.errors,
                "warnings": results.summary.warnings,
                "advisories": results.summary.advisories
            },
            "issues": [],
            "recommendations": []
        }
        
        # Categorize findings
        for finding in results.findings:
            issue_data = {
                "severity": finding.severity.value,
                "message": finding.message,
                "field": finding.field,
                "suggestion": finding.suggestion
            }
            
            if finding.severity.value in ["ERROR", "WARNING"]:
                report["issues"].append(issue_data)
            else:  # ADVISORY
                report["recommendations"].append(issue_data)
        
        return report
    
    def _should_accept_submission(self, results, strict_mode: bool) -> bool:
        """Determine if submission should be accepted."""
        if results.status == "FAIL":
            return False
        
        if strict_mode and results.summary.warnings > 0:
            return False
        
        return True
    
    def generate_feedback_email(self, report: Dict[str, Any]) -> str:
        """Generate feedback email content for submitters."""
        if report["accepted"]:
            subject = "✅ Submission Accepted - Quality Recommendations"
            greeting = "Great news! Your submission has been accepted."
        else:
            subject = "❌ Submission Requires Attention"
            greeting = "Your submission needs some improvements before it can be accepted."
        
        content = [
            f"Subject: {subject}",
            "",
            "Dear Researcher,",
            "",
            greeting,
            "",
            f"Validation Summary:",
            f"- Profile used: {report['profile_used']}",
            f"- Total checks: {report['summary']['total_checks']}",
            f"- Passed: {report['summary']['passed']}",
            f"- Issues: {report['summary']['errors'] + report['summary']['warnings']}",
            f"- Recommendations: {report['summary']['advisories']}",
            ""
        ]
        
        if report["issues"]:
            content.extend([
                "Issues that need to be addressed:",
                ""
            ])
            for issue in report["issues"]:
                content.append(f"• [{issue['severity']}] {issue['message']}")
                if issue['field']:
                    content.append(f"  Field: {issue['field']}")
                if issue['suggestion']:
                    content.append(f"  Suggestion: {issue['suggestion']}")
                content.append("")
        
        if report["recommendations"]:
            content.extend([
                "Recommendations for improvement:",
                ""
            ])
            for rec in report["recommendations"]:
                content.append(f"• {rec['message']}")
                if rec['suggestion']:
                    content.append(f"  Suggestion: {rec['suggestion']}")
                content.append("")
        
        content.extend([
            "If you have questions, please contact our support team.",
            "",
            "Best regards,",
            "Repository Team"
        ])
        
        return "\n".join(content)


def simulate_submission_workflow():
    """Simulate a repository submission workflow."""
    
    # Initialize validator
    validator = RepositorySubmissionValidator(profile="zenodo_complete")
    
    # Simulate different submission scenarios
    scenarios = [
        {
            "name": "High Quality Submission",
            "metadata": {
                "title": "Comprehensive Climate Dataset for Arctic Research 2020-2023",
                "creators": [
                    {
                        "name": "Smith, Dr. John A.",
                        "orcid": "0000-0002-1825-0097",
                        "affiliation": "Arctic Research Institute"
                    }
                ],
                "description": "This comprehensive dataset contains detailed temperature, precipitation, and ice coverage measurements from 15 Arctic monitoring stations collected between 2020 and 2023. The data includes hourly measurements processed using standardized quality control procedures and is suitable for climate trend analysis and modeling applications. All data has been quality-controlled and validated according to WMO standards.",
                "subjects": ["climate change", "arctic research", "temperature data", "precipitation", "ice coverage"],
                "license": "CC-BY-4.0",
                "language": "en",
                "resource_type": "dataset"
            }
        },
        {
            "name": "Incomplete Submission",
            "metadata": {
                "title": "Research Data",
                "creators": [{"name": "Researcher"}],
                "description": "Data"
            }
        },
        {
            "name": "Submission with Issues",
            "metadata": {
                "title": "Climate Analysis Dataset",
                "creators": [
                    {
                        "name": "Johnson, Sarah",
                        "orcid": "invalid-orcid"  # Invalid ORCID
                    }
                ],
                "description": "Climate data for analysis purposes.",  # Too short
                "subjects": ["data"],  # Too few keywords
                "license": "custom-license",  # Invalid license
                "language": "xyz"  # Invalid language
            }
        }
    ]
    
    for scenario in scenarios:
        print(f"\n{'='*60}")
        print(f"Scenario: {scenario['name']}")
        print('='*60)
        
        # Validate submission
        report = validator.validate_submission(scenario["metadata"])
        
        # Print report summary
        print(f"Accepted: {'✅ Yes' if report['accepted'] else '❌ No'}")
        print(f"Status: {report['validation_status']}")
        print(f"Issues: {len(report['issues'])}")
        print(f"Recommendations: {len(report['recommendations'])}")
        
        # Generate and print feedback email
        email = validator.generate_feedback_email(report)
        print(f"\nFeedback Email:")
        print("-" * 40)
        print(email)


def main():
    """Main function to run the integration example."""
    print("pyQuARC-lite Repository Integration Example")
    print("=" * 50)
    
    simulate_submission_workflow()
    
    print(f"\n{'='*60}")
    print("Integration Example Complete")
    print("=" * 60)
    print("\nThis example demonstrates how pyQuARC-lite can be integrated")
    print("into repository submission workflows to provide automated")
    print("quality assessment and user feedback.")


if __name__ == "__main__":
    main()