"""
Data models for pyQuARC-lite validation results and configuration.
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field


class RuleSeverity(str, Enum):
    """Severity levels for validation findings."""
    ERROR = "ERROR"
    WARNING = "WARNING" 
    ADVISORY = "ADVISORY"


class Finding(BaseModel):
    """A single validation finding."""
    rule_id: str = Field(..., description="Unique identifier for the rule")
    severity: RuleSeverity = Field(..., description="Severity level of the finding")
    message: str = Field(..., description="Human-readable description of the issue")
    field: Optional[str] = Field(None, description="Metadata field that triggered the finding")
    suggestion: Optional[str] = Field(None, description="Suggested improvement")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional context")


class ValidationSummary(BaseModel):
    """Summary statistics for validation results."""
    total_checks: int = Field(..., description="Total number of checks performed")
    passed: int = Field(..., description="Number of checks that passed")
    warnings: int = Field(0, description="Number of warnings generated")
    advisories: int = Field(0, description="Number of advisories generated") 
    errors: int = Field(0, description="Number of errors found")


class ValidationResult(BaseModel):
    """Complete validation result."""
    status: str = Field(..., description="Overall validation status")
    profile: str = Field(..., description="Validation profile used")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Validation timestamp")
    summary: ValidationSummary = Field(..., description="Validation summary statistics")
    findings: List[Finding] = Field(default_factory=list, description="List of validation findings")
    metadata_hash: Optional[str] = Field(None, description="Hash of validated metadata")


class RuleConfig(BaseModel):
    """Configuration for a validation rule."""
    enabled: bool = Field(True, description="Whether the rule is enabled")
    severity: RuleSeverity = Field(RuleSeverity.WARNING, description="Severity level for findings")
    parameters: Optional[Dict[str, Any]] = Field(None, description="Rule-specific parameters")


class ValidationProfile(BaseModel):
    """A validation profile containing rule configurations."""
    profile_name: str = Field(..., description="Unique profile identifier")
    description: str = Field(..., description="Human-readable profile description")
    version: str = Field("1.0", description="Profile version")
    rules: Dict[str, RuleConfig] = Field(..., description="Rule configurations")
    metadata_schema: Optional[str] = Field(None, description="Target metadata schema")


class MetadataRecord(BaseModel):
    """Generic metadata record structure."""
    title: Optional[str] = None
    creators: Optional[List[Dict[str, Any]]] = None
    description: Optional[str] = None
    subjects: Optional[List[str]] = None
    identifiers: Optional[List[Dict[str, str]]] = None
    dates: Optional[List[Dict[str, str]]] = None
    language: Optional[str] = None
    license: Optional[str] = None
    version: Optional[str] = None
    
    # Allow additional fields
    class Config:
        extra = "allow"