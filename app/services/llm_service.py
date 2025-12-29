"""LLM 서비스 - OpenAI API 호출 및 결과 파싱"""
import json
from typing import Dict, Any
from pydantic import BaseModel, Field, ValidationError

from app.config import config
from openai import OpenAI


class AnalysisResult(BaseModel):
    """LLM 분석 결과 스키마"""
    summary: str = Field(..., description="상담 내용 요약")
    category: str = Field(..., description="카테고리")
    confidence: float = Field(..., ge=0.0, le=1.0, description="신뢰도 (0.0-1.0)")
    severity: str = Field(..., description="심각도")
    severity_reason: str = Field(..., description="심각도 판단 이유")
    product_matches: Dict[str, Any] = Field(default_factory=dict, description="제품 매칭 정보")
    rag_snippets: Dict[str, Any] = Field(default_factory=dict, description="RAG 스니펫")
    draft_reply_customer: str = Field(default="", description="고객 응답 초안")
    next_actions: Dict[str, Any] = Field(default_factory=dict, description="다음 액션")
    routing_recommendation: Dict[str, Any] = Field(default_factory=dict, description="라우팅 추천")
    red_flags: Dict[str, Any] = Field(default_factory=dict, description="주의 사항")
    clarifying_questions: Dict[str, Any] = Field(default_factory=dict, description="명확화 질문")


class LLMService:
    """LLM 서비스"""
    
    def __init__(self):
        self.client = OpenAI(api_key=config.OPENAI_API_KEY)
    
    def analyze_support_log(self, raw_text: str) -> AnalysisResult:
        """
        상담 로그 분석
        
        Args:
            raw_text: 원본 상담 로그 텍스트
            
        Returns:
            AnalysisResult: 분석 결과
            
        Raises:
            ValueError: LLM 응답 파싱 실패 시
        """
        prompt = self._build_prompt(raw_text)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",  # Phase 1에서는 간단한 모델 사용
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert support log analyzer. Always respond with valid JSON only."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.3
            )
            
            # JSON 파싱
            result_json = json.loads(response.choices[0].message.content)
            
            # Pydantic으로 검증
            analysis_result = AnalysisResult(**result_json)
            
            return analysis_result
            
        except json.JSONDecodeError as e:
            raise ValueError(f"LLM 응답 JSON 파싱 실패: {e}")
        except ValidationError as e:
            raise ValueError(f"LLM 응답 스키마 검증 실패: {e}")
        except Exception as e:
            raise ValueError(f"LLM 호출 실패: {e}")
    
    def _build_prompt(self, raw_text: str) -> str:
        """프롬프트 생성"""
        return f"""다음 상담 로그를 분석하여 JSON 형식으로 응답해주세요.

상담 로그:
{raw_text}

응답 형식 (JSON):
{{
    "summary": "상담 내용 요약 (한국어)",
    "category": "카테고리 (예: 기술지원, 환불, 기능문의 등)",
    "confidence": 0.95,
    "severity": "심각도 (LOW, MEDIUM, HIGH, CRITICAL)",
    "severity_reason": "심각도 판단 이유",
    "product_matches": {{}},
    "rag_snippets": {{}},
    "draft_reply_customer": "고객에게 보낼 응답 초안 (한국어)",
    "next_actions": {{}},
    "routing_recommendation": {{}},
    "red_flags": {{}},
    "clarifying_questions": {{}}
}}

주의사항:
- 모든 필드는 필수입니다
- confidence는 0.0~1.0 사이의 숫자입니다
- JSON 형식만 응답하고 다른 텍스트는 포함하지 마세요."""

