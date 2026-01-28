"""
pyQuARC-lite: Lightweight metadata quality assessment for research repositories.

A streamlined version of NASA's pyQuARC tool, designed for submission-time
metadata validation in research repository workflows.
"""

from .validator import MetadataValidator
from .models import ValidationResult, Finding, RuleSeverity
from .profiles import ProfileManager
from .rules import RuleRegistry

__version__ = "0.1.0"
__author__ = "pyQuARC-lite Contributors"

__all__ = [
    "MetadataValidator",
    "ValidationResult", 
    "Finding",
    "RuleSeverity",
    "ProfileManager",
    "RuleRegistry"
]