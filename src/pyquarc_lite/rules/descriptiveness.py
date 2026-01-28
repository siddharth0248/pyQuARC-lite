"""
Descriptiveness validation rule.
"""

import re
from typing import Any, Dict, List
from .base import BaseRule
from ..models import Finding


class DescriptivenessRule(BaseRule):
    """Validates descriptiveness and informativeness of metadata."""
    
    def validate(self, metadata: Dict[str, Any]) -> List[Finding]:
        """
        Validate descriptiveness of metadata.
        
        Args:
            metadata: The metadata record to validate
            
        Returns:
            List of findings for insufficient descriptiveness
        """
        findings = []
        
        if not self.enabled:
            return findings
        
        # Check description length and quality
        self._check_description_quality(metadata, findings)
        
        # Check title informativeness
        self._check_title_quality(metadata, findings)
        
        # Check keyword adequacy
        self._check_keyword_adequacy(metadata, findings)
        
        return findings
    
    def _check_description_quality(self, metadata: Dict[str, Any], findings: List[Finding]):
        """Check description length and informativeness."""
        description = metadata.get("description", "")
        
        if not description:
            return
        
        # Check minimum length
        min_length = self.parameters.get("min_description_length", 50)
        if len(description.strip()) < min_length:
            findings.append(self.create_finding(
                message=f"Description is shorter than recommended minimum ({min_length} characters)",
                field="description",
                suggestion="Consider expanding the description to provide more context"
            ))
        
        # Check for generic/uninformative descriptions
        generic_patterns = [
            r"^data$",
            r"^dataset$",
            r"^research data$",
            r"^no description$",
            r"^n/a$",
            r"^tbd$",
            r"^to be determined$"
        ]
        
        desc_lower = description.lower().strip()
        for pattern in generic_patterns:
            if re.match(pattern, desc_lower):
                findings.append(self.create_finding(
                    message="Description appears to be generic or placeholder text",
                    field="description",
                    suggestion="Provide a specific, informative description of the content"
                ))
                break
    
    def _check_title_quality(self, metadata: Dict[str, Any], findings: List[Finding]):
        """Check title informativeness."""
        title = metadata.get("title", "")
        
        if not title:
            return
        
        # Check minimum length
        min_length = self.parameters.get("min_title_length", 10)
        if len(title.strip()) < min_length:
            findings.append(self.create_finding(
                message=f"Title is shorter than recommended minimum ({min_length} characters)",
                field="title",
                suggestion="Consider a more descriptive title"
            ))
        
        # Check for generic titles
        generic_patterns = [
            r"^data$",
            r"^dataset$",
            r"^untitled$",
            r"^new dataset$",
            r"^research$",
            r"^test$"
        ]
        
        title_lower = title.lower().strip()
        for pattern in generic_patterns:
            if re.match(pattern, title_lower):
                findings.append(self.create_finding(
                    message="Title appears to be generic or uninformative",
                    field="title",
                    suggestion="Use a specific, descriptive title that explains the content"
                ))
                break
    
    def _check_keyword_adequacy(self, metadata: Dict[str, Any], findings: List[Finding]):
        """Check keyword/subject adequacy."""
        subjects = metadata.get("subjects", [])
        keywords = metadata.get("keywords", [])
        
        # Combine subjects and keywords
        all_keywords = []
        if isinstance(subjects, list):
            all_keywords.extend(subjects)
        if isinstance(keywords, list):
            all_keywords.extend(keywords)
        
        # Check minimum number of keywords
        min_keywords = self.parameters.get("min_keywords", 3)
        if len(all_keywords) < min_keywords:
            findings.append(self.create_finding(
                message=f"Fewer than {min_keywords} keywords/subjects provided",
                field="subjects" if subjects else "keywords",
                suggestion=f"Consider adding more keywords to improve discoverability (minimum {min_keywords})"
            ))
        
        # Check for overly generic keywords
        generic_keywords = {
            "data", "dataset", "research", "science", "study", "analysis",
            "information", "results", "findings"
        }
        
        generic_count = sum(1 for kw in all_keywords 
                          if isinstance(kw, str) and kw.lower().strip() in generic_keywords)
        
        if generic_count > len(all_keywords) * 0.5:  # More than 50% generic
            findings.append(self.create_finding(
                message="Many keywords appear to be generic",
                field="subjects" if subjects else "keywords",
                suggestion="Use more specific, domain-relevant keywords"
            ))