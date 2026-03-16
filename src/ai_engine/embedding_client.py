from google import genai
from google.genai import types
import os
import time

class EmbeddingClient:
    """
    Gemini 임베딩 생성 클라이언트
    
    지원 모델:
    - gemini-embedding-001 (권장, 최신)
    - text-embedding-004 (구버전)
    
    출력 차원: 768 (권장), 1536, 3072
    """
    def __init__(self, api_key: str, model_name: str = "gemini-embedding-001", output_dimensionality: int = 768):
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name
        self.output_dimensionality = output_dimensionality

    def generate_embedding(self, text: str, task_type: str = "RETRIEVAL_DOCUMENT") -> list[float] | None:
        """
        텍스트 임베딩 생성
        
        Args:
            text: 임베딩할 텍스트
            task_type: 작업 유형
                - RETRIEVAL_DOCUMENT: 문서 검색용 (기본값)
                - RETRIEVAL_QUERY: 검색 쿼리용
                - CODE_RETRIEVAL_QUERY: 코드 검색 쿼리용
                - SEMANTIC_SIMILARITY: 유사도 비교용
                - CLASSIFICATION: 분류용
                - CLUSTERING: 클러스터링용
        
        Returns:
            임베딩 벡터 (list[float]) 또는 None (실패 시)
        """
        max_retries = 3
        retry_delay = 5
        
        for attempt in range(max_retries + 1):
            try:
                # Rate limiting을 위한 대기
                time.sleep(1)
                
                result = self.client.models.embed_content(
                    model=self.model_name,
                    contents=text,
                    config=types.EmbedContentConfig(
                        task_type=task_type,
                        output_dimensionality=self.output_dimensionality
                    )
                )
                
                return result.embeddings[0].values
                
            except Exception as e:
                error_msg = str(e)
                if "ResourceExhausted" in str(type(e).__name__) or "429" in error_msg:
                    if attempt < max_retries:
                        print(f"임베딩 API 속도 제한 초과. {retry_delay}초 대기 중... (시도 {attempt + 1}/{max_retries})")
                        time.sleep(retry_delay)
                        retry_delay *= 2
                        continue
                elif "404" in error_msg or "not found" in error_msg.lower():
                    print(f"임베딩 모델을 찾을 수 없습니다: {self.model_name}")
                    print(f"권장 모델: gemini-embedding-001")
                    return None
                    
                print(f"임베딩 API 오류: {e}")
                return None
                
        print(f"최대 재시도 횟수 초과. 임베딩 생성 실패.")
        return None
    
    def generate_batch_embeddings(self, texts: list[str], task_type: str = "RETRIEVAL_DOCUMENT") -> list[list[float]]:
        """
        여러 텍스트의 임베딩을 배치로 생성
        
        Args:
            texts: 임베딩할 텍스트 리스트
            task_type: 작업 유형
        
        Returns:
            임베딩 벡터 리스트
        """
        embeddings = []
        
        for i, text in enumerate(texts):
            print(f"임베딩 생성 중... ({i+1}/{len(texts)})")
            embedding = self.generate_embedding(text, task_type)
            if embedding:
                embeddings.append(embedding)
            else:
                print(f"경고: 텍스트 {i+1}의 임베딩 생성 실패")
                
        return embeddings
