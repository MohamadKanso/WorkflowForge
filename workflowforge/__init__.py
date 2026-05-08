"""WorkflowForge turns messy operational context into structured workflow output."""

from .engine import analyse_context
from .models import AnalysisResult, Opportunity, WorkflowStep

__all__ = ["AnalysisResult", "Opportunity", "WorkflowStep", "analyse_context"]

