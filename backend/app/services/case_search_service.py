"""
Case Search Service for Similar Case Search Feature.

This service provides semantic and full-text search capabilities for legal cases
using OpenAI embeddings and PostgreSQL's TSVECTOR/pgvector.
"""

from typing import Optional
from sqlalchemy import select, text, func
from sqlalchemy.ext.asyncio import AsyncSession
from openai import AsyncOpenAI
from app.config import settings
from app.legal_case_models import LegalCase
import logging

logger = logging.getLogger(__name__)


class CaseSearchService:
    """Service for searching similar legal cases."""
    
    def __init__(self):
        self.client = None
        
        # Prefer EMBEDDING_* settings, fall back to OPENAI_*
        api_key = settings.EMBEDDING_API_KEY or settings.OPENAI_API_KEY
        base_url = settings.EMBEDDING_BASE_URL or settings.OPENAI_BASE_URL
        
        if api_key:
            self.client = AsyncOpenAI(
                api_key=api_key,
                base_url=base_url
            )
        self._pgvector_available: Optional[bool] = None
    
    async def get_embedding(self, text: str, model: str = None) -> list[float]:
        """
        Generate embedding vector for the given text using OpenAI.
        
        Args:
            text: Text to generate embedding for
            model: OpenAI embedding model name (defaults to settings)
        
        Returns:
            List of floats representing the embedding vector (dimensions depend on model, e.g. 1536 or 1024)
        """
        if not self.client:
            raise ValueError("Embedding client not configured")
            
        model = model or settings.EMBEDDING_MODEL or settings.OPENAI_EMBEDDING_MODEL
        
        # Truncate text if too long (embedding models have token limits)
        max_chars = 8000  # Conservative limit
        if len(text) > max_chars:
            text = text[:max_chars]
        
        response = await self.client.embeddings.create(
            model=model,
            input=text
        )
        return response.data[0].embedding
    
    async def check_pgvector_available(self, db: AsyncSession) -> bool:
        """Check if pgvector extension is available in the database."""
        if self._pgvector_available is not None:
            return self._pgvector_available
        
        result = await db.execute(
            text("SELECT 1 FROM pg_extension WHERE extname = 'vector'")
        )
        self._pgvector_available = result.fetchone() is not None
        return self._pgvector_available
    
    async def search_similar_cases(
        self,
        db: AsyncSession,
        query_text: str,
        case_type: Optional[str] = None,
        limit: int = 5,
        semantic_weight: float = 0.7
    ) -> list[dict]:
        """
        Search for similar legal cases using hybrid search.
        
        Combines semantic similarity (via embeddings) and keyword matching (via TSVECTOR).
        
        Args:
            db: Database session
            query_text: User's case description or search query
            case_type: Optional filter by case type (e.g., "民事案件", "刑事案件")
            limit: Maximum number of results to return
            semantic_weight: Weight for semantic search (0-1), keyword gets 1-semantic_weight
        
        Returns:
            List of similar cases with similarity scores
        """
        has_pgvector = await self.check_pgvector_available(db)
        
        if has_pgvector and self.client:
            # Hybrid search with semantic + full-text
            return await self._hybrid_search(db, query_text, case_type, limit, semantic_weight)
        else:
            # Fallback to keyword-only search
            return await self._keyword_search(db, query_text, case_type, limit)
    
    async def _hybrid_search(
        self,
        db: AsyncSession,
        query_text: str,
        case_type: Optional[str],
        limit: int,
        semantic_weight: float
    ) -> list[dict]:
        """Perform hybrid semantic + keyword search."""
        # Generate embedding for query
        try:
            query_embedding = await self.get_embedding(query_text)
        except Exception as e:
            logger.warning(f"Failed to generate embedding, falling back to keyword search: {e}")
            return await self._keyword_search(db, query_text, case_type, limit)
        
        # Build the hybrid search query
        # Semantic similarity: 1 - cosine_distance
        # Full-text rank: ts_rank
        embedding_str = "[" + ",".join(str(x) for x in query_embedding) + "]"
        
        sql = text("""
            WITH ranked_cases AS (
                SELECT 
                    id,
                    case_number,
                    title,
                    court_name,
                    case_type,
                    procedure_stage,
                    judgment_date,
                    case_category_texts,
                    keywords,
                    facts_summary,
                    court_opinion,
                    judgment_result,
                    legal_provisions,
                    (1 - (embedding <=> CAST(:embedding AS vector))) AS semantic_score,
                    ts_rank(search_vector, plainto_tsquery('simple', :query)) AS keyword_score
                FROM legal_cases
                WHERE (CAST(:case_type AS VARCHAR) IS NULL OR case_type = CAST(:case_type AS VARCHAR))
                  AND embedding IS NOT NULL
            )
            SELECT *,
                (semantic_score * :semantic_weight + keyword_score * :keyword_weight) AS combined_score
            FROM ranked_cases
            ORDER BY combined_score DESC
            LIMIT :limit
        """)
        
        result = await db.execute(sql, {
            "embedding": embedding_str,
            "query": query_text,
            "case_type": case_type,
            "semantic_weight": semantic_weight,
            "keyword_weight": 1 - semantic_weight,
            "limit": limit
        })
        
        rows = result.fetchall()
        return [self._row_to_dict(row) for row in rows]
    
    async def _keyword_search(
        self,
        db: AsyncSession,
        query_text: str,
        case_type: Optional[str],
        limit: int
    ) -> list[dict]:
        """Fallback to keyword-only search using TSVECTOR."""
        sql = text("""
            SELECT 
                id,
                case_number,
                title,
                court_name,
                case_type,
                procedure_stage,
                judgment_date,
                case_category_texts,
                keywords,
                facts_summary,
                court_opinion,
                judgment_result,
                legal_provisions,
                ts_rank(search_vector, plainto_tsquery('simple', :query)) AS keyword_score,
                0.0 AS semantic_score,
                ts_rank(search_vector, plainto_tsquery('simple', :query)) AS combined_score
            FROM legal_cases
            WHERE (:case_type IS NULL OR case_type = :case_type)
              AND (search_vector @@ plainto_tsquery('simple', :query) OR :query = '')
            ORDER BY combined_score DESC
            LIMIT :limit
        """)
        
        result = await db.execute(sql, {
            "query": query_text,
            "case_type": case_type,
            "limit": limit
        })
        
        rows = result.fetchall()
        return [self._row_to_dict(row) for row in rows]
    
    def _row_to_dict(self, row) -> dict:
        """Convert database row to dictionary."""
        return {
            "id": row.id,
            "case_number": row.case_number,
            "title": row.title,
            "court_name": row.court_name,
            "case_type": row.case_type,
            "procedure_stage": row.procedure_stage,
            "judgment_date": str(row.judgment_date) if row.judgment_date else None,
            "case_categories": row.case_category_texts or [],
            "keywords": row.keywords or [],
            "facts_summary": row.facts_summary,
            "court_opinion": row.court_opinion,
            "judgment_result": row.judgment_result,
            "legal_provisions": row.legal_provisions or [],
            "similarity_score": round(float(row.combined_score or 0), 4),
            "semantic_score": round(float(row.semantic_score or 0), 4),
            "keyword_score": round(float(row.keyword_score or 0), 4),
        }
    
    async def import_case(
        self,
        db: AsyncSession,
        case_data: dict,
        generate_embedding: bool = True
    ) -> LegalCase:
        """
        Import a single legal case from JSON data.
        
        Args:
            db: Database session
            case_data: Dictionary with case fields (samples.json format)
            generate_embedding: Whether to generate embedding for the case
        
        Returns:
            Created LegalCase object
        """
        legal_case = LegalCase.from_json(case_data)
        
        # Generate search text for embedding
        if generate_embedding and self.client:
            try:
                searchable_text = legal_case.get_searchable_text()
                if searchable_text:
                    embedding = await self.get_embedding(searchable_text)
                    # Store as list (will be converted by pgvector)
                    legal_case.embedding = embedding
            except Exception as e:
                logger.warning(f"Failed to generate embedding for case {legal_case.case_number}: {e}")
        
        # Generate search vector for full-text search
        # This will be populated by the database if we have triggers, 
        # or we can do it explicitly here
        search_text = " ".join(filter(None, [
            legal_case.title,
            legal_case.facts_summary,
            legal_case.court_opinion,
            " ".join(legal_case.case_category_texts or []),
            " ".join(legal_case.keywords or [])
        ]))
        
        db.add(legal_case)
        await db.flush()
        
        # Update search_vector using SQL
        await db.execute(
            text("""
                UPDATE legal_cases 
                SET search_vector = to_tsvector('simple', :search_text)
                WHERE id = :id
            """),
            {"search_text": search_text, "id": legal_case.id}
        )
        
        return legal_case
    
    async def get_case_by_id(self, db: AsyncSession, case_id: str) -> Optional[LegalCase]:
        """Get a legal case by ID."""
        result = await db.execute(
            select(LegalCase).where(LegalCase.id == case_id)
        )
        return result.scalar_one_or_none()
    
    async def get_case_count(self, db: AsyncSession) -> int:
        """Get total number of legal cases."""
        result = await db.execute(select(func.count(LegalCase.id)))
        return result.scalar() or 0


# Singleton instance
case_search_service = CaseSearchService()
