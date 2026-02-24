"""
Modular Lawyer Recommendation Engine.

Provides a pluggable scorer pipeline for ranking lawyers based on
multiple dimensions (specialty, semantic similarity, location,
qualification, workload, diversity, activity).
"""

from app.services.recommendation.engine import RecommendationEngine

__all__ = ["RecommendationEngine"]
