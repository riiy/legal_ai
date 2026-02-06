"""
Lawyer Recommendation Service V2.

This service provides lawyer recommendations using a hybrid approach:
1. Specialty matching (30%)
2. Semantic similarity with lawyer classic cases via embeddings (25%)
3. Location matching (15%)
4. Lawyer qualifications (15%)
5. Lawyer points balance (10%)
6. Activity and ratings (5%)
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, case, text, or_
from sqlalchemy.dialects.postgresql import JSONB
from app.models import Lawyer, LawyerClassicCase
from app.schemas import RecommendRequest
from datetime import datetime, timedelta
from typing import List, Optional
import logging
import re

logger = logging.getLogger(__name__)

# 中国主要城市/省份列表，用于从对话中提取地区
CHINA_LOCATIONS = [
    # 直辖市
    "北京", "上海", "天津", "重庆",
    # 省份
    "河北", "山西", "辽宁", "吉林", "黑龙江", "江苏", "浙江", "安徽", "福建", "江西",
    "山东", "河南", "湖北", "湖南", "广东", "海南", "四川", "贵州", "云南", "陕西",
    "甘肃", "青海", "台湾",
    # 自治区
    "内蒙古", "广西", "西藏", "宁夏", "新疆",
    # 特别行政区
    "香港", "澳门",
    # 主要城市
    "深圳", "广州", "杭州", "南京", "苏州", "武汉", "成都", "西安", "青岛", "大连",
    "厦门", "宁波", "无锡", "佛山", "东莞", "珠海", "长沙", "郑州", "沈阳", "济南",
    "哈尔滨", "长春", "石家庄", "太原", "合肥", "南昌", "福州", "昆明", "贵阳",
    "南宁", "兰州", "西宁", "银川", "乌鲁木齐", "呼和浩特", "拉萨", "海口", "三亚",
]


class RecommendationService:
    """Service for recommending lawyers based on case details."""
    
    # Updated weight configuration
    SPECIALTY_WEIGHT = 0.30
    SIMILARITY_WEIGHT = 0.25
    LOCATION_WEIGHT = 0.15
    QUALIFICATION_WEIGHT = 0.15
    POINTS_WEIGHT = 0.10
    ACTIVITY_WEIGHT = 0.05
    
    @staticmethod
    def extract_location_from_text(text: str) -> Optional[str]:
        """
        从文本中提取地区信息。
        优先匹配城市，然后匹配省份。
        """
        if not text:
            return None
        
        # 按城市长度降序排列，优先匹配更长的名称
        sorted_locations = sorted(CHINA_LOCATIONS, key=len, reverse=True)
        
        for location in sorted_locations:
            if location in text:
                return location
        
        return None
    
    @staticmethod
    async def get_embedding_service():
        """Lazy load CaseSearchService to avoid circular imports."""
        from app.services.case_search_service import case_search_service
        return case_search_service
    
    @staticmethod
    async def get_recommendations(db: AsyncSession, request: RecommendRequest) -> List[Lawyer]:
        """
        Legacy method for backward compatibility.
        Delegates to get_recommendations_v2 if case_description is provided.
        """
        if request.case_description:
            return await RecommendationService.get_recommendations_v2(db, request)
        
        # Original scoring logic for backward compatibility
        is_postgres = db.bind.dialect.name == "postgresql"
        
        if is_postgres:
            expertise_cond = text(f"specialties @> '[\"{request.legal_field}\"]'")
        else:
            expertise_cond = Lawyer.specialties.contains(request.legal_field)

        expertise_score = case(
            (expertise_cond, 50),
            else_=0
        )

        verified_score = case(
            (Lawyer.verified == True, 30),
            else_=0
        )

        location_score = case(
            (Lawyer.location == request.location, 20),
            else_=0
        )

        rating_score = (Lawyer.rating / 5.0) * 10.0

        recent_threshold = datetime.now() - timedelta(days=7)
        activity_score = case(
            (Lawyer.updated_at >= recent_threshold, 5),
            else_=0
        )

        total_score = expertise_score + verified_score + location_score + rating_score + activity_score

        query = (
            select(Lawyer)
            .where(Lawyer.is_email_verified == True)
            .order_by(total_score.desc(), Lawyer.rating.desc())
            .limit(request.limit)
        )

        result = await db.execute(query)
        return result.scalars().all()
    
    @staticmethod
    async def get_recommendations_v2(db: AsyncSession, request: RecommendRequest) -> List[Lawyer]:
        """
        Enhanced recommendation using semantic similarity.
        
        Scoring breakdown:
        - Specialty matching: 30% (exact match with legal_field)
        - Classic case similarity: 25% (embedding cosine similarity)
        - Location matching: 15% (case mentions location or user IP location)
        - Lawyer qualifications: 15% (verified, experience, win_rate)
        - Lawyer points: 10% (higher balance = higher weight)
        - Activity and ratings: 5% (rating, recency)
        """
        is_postgres = db.bind.dialect.name == "postgresql"
        
        # 确定最终使用的地区
        # 优先级：案情描述中提取的地区 > 请求中指定的 location > 用户 IP 反解的 user_location
        effective_location = None
        
        if request.case_description:
            extracted_location = RecommendationService.extract_location_from_text(request.case_description)
            if extracted_location:
                effective_location = extracted_location
                logger.info(f"Extracted location from case description: {extracted_location}")
        
        if not effective_location and request.location:
            effective_location = request.location
        
        if not effective_location and request.user_location:
            effective_location = request.user_location
            logger.info(f"Using user IP location: {request.user_location}")
        
        # Get case embedding for semantic search
        case_embedding = None
        if request.case_description:
            try:
                embedding_service = await RecommendationService.get_embedding_service()
                case_embedding = await embedding_service.get_embedding(request.case_description)
            except Exception as e:
                logger.warning(f"Failed to generate case embedding, falling back to basic matching: {e}")
        
        if is_postgres and case_embedding:
            return await RecommendationService._hybrid_recommendation(
                db, request, case_embedding, effective_location
            )
        else:
            # Fallback to basic matching
            return await RecommendationService.get_recommendations(db, RecommendRequest(
                legal_field=request.legal_field,
                location=effective_location,
                limit=request.limit
            ))
    
    @staticmethod
    async def _hybrid_recommendation(
        db: AsyncSession,
        request: RecommendRequest,
        case_embedding: List[float],
        effective_location: Optional[str]
    ) -> List[Lawyer]:
        """
        Perform hybrid recommendation using semantic similarity + other factors.
        """
        embedding_str = "[" + ",".join(str(x) for x in case_embedding) + "]"
        
        sql = text("""
            WITH lawyer_similarity AS (
                -- Calculate max similarity with each lawyer's classic cases
                SELECT 
                    lcc.lawyer_id,
                    MAX(1 - (lcc.embedding <=> CAST(:embedding AS vector))) AS max_similarity
                FROM lawyer_classic_cases lcc
                WHERE lcc.embedding IS NOT NULL
                GROUP BY lcc.lawyer_id
            ),
            lawyer_points AS (
                -- Get lawyer point balances
                SELECT 
                    lawyer_id,
                    balance
                FROM lawyer_point_accounts
            ),
            scored_lawyers AS (
                SELECT 
                    l.*,
                    -- Specialty matching: 30%
                    CASE 
                        WHEN l.specialties @> CAST(:legal_field_json AS jsonb) THEN 1.0
                        ELSE 0.0
                    END AS specialty_score,
                    -- Similarity score: 25% 
                    COALESCE(ls.max_similarity, 0) AS similarity_score,
                    -- Location matching: 15% (fuzzy match using LIKE for city/province)
                    CASE 
                        WHEN CAST(:location AS TEXT) IS NOT NULL AND (
                            l.location LIKE '%' || CAST(:location AS TEXT) || '%' OR 
                            CAST(:location AS TEXT) LIKE '%' || l.location || '%'
                        ) THEN 1.0
                        ELSE 0.0
                    END AS location_score,
                    -- Qualification score: 15% (verified, experience, win_rate)
                    (
                        CASE WHEN l.verified THEN 0.4 ELSE 0 END +
                        LEAST(l.experience::float / 20.0, 1.0) * 0.3 +
                        COALESCE(l.win_rate, 0) / 100.0 * 0.3
                    ) AS qualification_score,
                    -- Points score: 10% (normalized by max balance, capped at 10000)
                    LEAST(COALESCE(lp.balance, 0)::float / 10000.0, 1.0) AS points_score,
                    -- Activity score: 5% (rating, recency)
                    (
                        l.rating / 5.0 * 0.6 +
                        CASE WHEN l.updated_at >= :recent_threshold THEN 0.4 ELSE 0 END
                    ) AS activity_score
                FROM lawyers l
                LEFT JOIN lawyer_similarity ls ON l.id = ls.lawyer_id
                LEFT JOIN lawyer_points lp ON l.id = lp.lawyer_id
                WHERE l.is_email_verified = true
            )
            SELECT 
                id, email, name, law_firm, license_number, phone, specialties,
                verified, rating, review_count, case_count, experience, win_rate,
                location, introduction, tags, created_at, updated_at, 
                is_email_verified, 
                -- Final weighted score
                (
                    specialty_score * :specialty_weight +
                    similarity_score * :similarity_weight +
                    location_score * :location_weight +
                    qualification_score * :qualification_weight +
                    points_score * :points_weight +
                    activity_score * :activity_weight
                ) AS final_score,
                specialty_score,
                similarity_score,
                location_score,
                qualification_score,
                points_score,
                activity_score
            FROM scored_lawyers
            ORDER BY final_score DESC, rating DESC
            LIMIT :limit
        """)
        
        recent_threshold = datetime.now() - timedelta(days=7)
        legal_field_json = f'["{request.legal_field}"]'
        
        result = await db.execute(sql, {
            "embedding": embedding_str,
            "legal_field_json": legal_field_json,
            "location": effective_location,
            "recent_threshold": recent_threshold,
            "specialty_weight": RecommendationService.SPECIALTY_WEIGHT,
            "similarity_weight": RecommendationService.SIMILARITY_WEIGHT,
            "location_weight": RecommendationService.LOCATION_WEIGHT,
            "qualification_weight": RecommendationService.QUALIFICATION_WEIGHT,
            "points_weight": RecommendationService.POINTS_WEIGHT,
            "activity_weight": RecommendationService.ACTIVITY_WEIGHT,
            "limit": request.limit
        })
        
        rows = result.fetchall()
        
        # Convert rows to Lawyer objects
        lawyers = []
        for row in rows:
            lawyer = Lawyer(
                id=row.id,
                email=row.email,
                name=row.name,
                law_firm=row.law_firm,
                license_number=row.license_number,
                phone=row.phone,
                specialties=row.specialties,
                verified=row.verified,
                rating=row.rating,
                review_count=row.review_count,
                case_count=row.case_count,
                experience=row.experience,
                win_rate=row.win_rate,
                location=row.location,
                introduction=row.introduction,
                tags=row.tags,
                created_at=row.created_at,
                updated_at=row.updated_at,
                is_email_verified=row.is_email_verified
            )
            # Debug info
            logger.debug(
                f"Lawyer {lawyer.name}: specialty={row.specialty_score:.2f}, "
                f"similarity={row.similarity_score:.2f}, "
                f"location={row.location_score:.2f}, "
                f"qualification={row.qualification_score:.2f}, "
                f"points={row.points_score:.2f}, "
                f"activity={row.activity_score:.2f}, "
                f"final={row.final_score:.2f}"
            )
            lawyers.append(lawyer)
        
        return lawyers
    
    @staticmethod
    async def generate_classic_case_embedding(
        db: AsyncSession, 
        classic_case: LawyerClassicCase
    ) -> Optional[List[float]]:
        """
        Generate embedding for a classic case.
        Call this when creating or updating a classic case.
        """
        try:
            embedding_service = await RecommendationService.get_embedding_service()
            if not embedding_service.client:
                logger.warning("OpenAI client not configured, skipping embedding generation")
                return None
            
            searchable_text = classic_case.get_searchable_text()
            if not searchable_text:
                return None
            
            embedding = await embedding_service.get_embedding(searchable_text)
            return embedding
        except Exception as e:
            logger.error(f"Failed to generate embedding for classic case {classic_case.id}: {e}")
            return None