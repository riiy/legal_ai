"""
Legal Case Models for Similar Case Search Feature.

This module defines the database model for storing legal case documents
with support for both full-text search (TSVECTOR) and semantic search (pgvector).
"""

from sqlalchemy import JSON, Column, Date, Index, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, TSVECTOR

from app.database import Base, generate_uuid

# Try to import pgvector, but make it optional for testing
try:
    from pgvector.sqlalchemy import Vector  # type: ignore[import-untyped]

    PGVECTOR_AVAILABLE = True
except ImportError:
    # Fallback for environments without pgvector
    Vector = None
    PGVECTOR_AVAILABLE = False


class LegalCase(Base):
    """
    法律案例模型 - 用于存储和搜索历史判例文书

    字段映射参考 samples.json:
    - s1: title (标题)
    - s2: court_name (法院)
    - s7: case_number (案号)
    - s8: case_type (案件类型: 民事/刑事)
    - s9: procedure_stage (审级)
    - s11: case categories (案由)
    - s17: parties (当事人)
    - s23: facts_summary (案件经过)
    - s26: court_opinion (本院认为)
    - s27: judgment_result (裁判结果)
    - s31: judgment_date (日期)
    - s45: keywords (关键词)
    - s47: legal_provisions (引用法条)
    - ayIds/ayTexts: case category hierarchy
    """

    __tablename__ = "legal_cases"

    # Primary Key
    id = Column(String, primary_key=True, default=generate_uuid, index=True)

    # Basic Information
    case_number = Column(String(100), unique=True, index=True, nullable=False)  # s7
    title = Column(String(500), nullable=False)  # s1
    court_name = Column(String(200))  # s2
    case_type = Column(String(50), index=True)  # s8 民事案件/刑事案件
    procedure_stage = Column(String(50))  # s9 民事一审/刑罚与执行变更
    judgment_date = Column(Date)  # s31

    # Case Categories (hierarchical)
    # SQLite compatibility: Use JSON instead of ARRAY
    case_category_ids = Column(ARRAY(String).with_variant(JSON, "sqlite"), index=True)  # type: ignore[var-annotated]  # ayIds
    case_category_texts = Column(ARRAY(String).with_variant(JSON, "sqlite"))  # type: ignore[var-annotated]  # ayTexts e.g. ["劳务合同纠纷", "合同纠纷", ...]

    # Core Content
    facts_summary = Column(Text)  # s23 案件经过
    facts_detail = Column(Text)  # s25 查明事实 (longer, civil cases)
    court_opinion = Column(Text)  # s26 本院认为
    judgment_result = Column(Text)  # s27 裁判结果

    # Search Optimization Fields
    keywords = Column(ARRAY(String).with_variant(JSON, "sqlite"))  # type: ignore[var-annotated]  # s45 法律关键词
    legal_provisions = Column(JSONB().with_variant(JSON, "sqlite"))  # s47 引用法条 [{tkx, fgid, fgmc}]
    parties = Column(ARRAY(String).with_variant(JSON, "sqlite"))  # type: ignore[var-annotated]  # s17 当事人 (anonymized)

    # Full-text Search Vector (populated via trigger or application)
    search_vector = Column(TSVECTOR().with_variant(Text, "sqlite"))

    # Semantic Search Embedding (4096-dim for Qwen3-Embedding-8B)
    # Using Column with nullable to handle environments without pgvector
    embedding = Column(Vector(4096) if PGVECTOR_AVAILABLE else Text, nullable=True)

    # Raw Data Storage
    raw_json = Column(JSONB().with_variant(JSON, "sqlite"))  # Store original JSON for future field extraction

    # Define table-level indexes
    __table_args__ = (
        # GIN index for full-text search
        Index("ix_legal_cases_search_vector", "search_vector", postgresql_using="gin"),
        # GIN index for array containment queries on category IDs
        Index("ix_legal_cases_category_ids", "case_category_ids", postgresql_using="gin"),
        # GIN index for keyword array
        Index("ix_legal_cases_keywords", "keywords", postgresql_using="gin"),
    )

    def __repr__(self):
        return f"<LegalCase(id={self.id}, case_number={self.case_number}, title={self.title[:30]}...)>"

    @classmethod
    def from_json(cls, data: dict) -> "LegalCase":
        """
        Create a LegalCase instance from a JSON document (samples.json format).

        Args:
            data: Dictionary with fields like s1, s7, s23, etc.

        Returns:
            LegalCase instance (not yet added to session)
        """
        from datetime import datetime

        # Parse date from s31 (format: "2025-02-01")
        judgment_date = None
        if data.get("s31"):
            try:
                judgment_date = datetime.strptime(data["s31"], "%Y-%m-%d").date()
            except ValueError:
                pass

        return cls(
            case_number=data.get("s7", ""),
            title=data.get("s1", ""),
            court_name=data.get("s2"),
            case_type=data.get("s8"),
            procedure_stage=data.get("s9"),
            judgment_date=judgment_date,
            case_category_ids=data.get("ayIds"),
            case_category_texts=data.get("ayTexts"),
            facts_summary=data.get("s23"),
            facts_detail=data.get("s25"),
            court_opinion=data.get("s26"),
            judgment_result=data.get("s27"),
            keywords=data.get("s45"),
            legal_provisions=data.get("s47"),
            parties=data.get("s17"),
            raw_json=data,
        )

    def get_searchable_text(self) -> str:
        """
        Combine relevant fields into a single text for embedding generation.
        Prioritizes facts and court opinion for semantic similarity.
        """
        parts: list[str] = []
        if self.title:
            parts.append(self.title)  # type: ignore[arg-type]
        if self.facts_summary:
            parts.append(self.facts_summary)  # type: ignore[arg-type]
        if self.court_opinion:
            parts.append(self.court_opinion)  # type: ignore[arg-type]
        if self.case_category_texts:
            parts.append(" ".join(self.case_category_texts))
        if self.keywords:
            parts.append(" ".join(self.keywords))
        return "\n".join(parts)
