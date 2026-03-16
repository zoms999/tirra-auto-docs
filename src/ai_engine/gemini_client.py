from google import genai
from google.genai import types
import os
import json
from src.parser.models import CodeChunk

import time

class GeminiClient:
    def __init__(self, api_key: str, model_name: str = "gemini-2.5-flash", temperature: float = 0.1):
        # 1. 새 SDK의 Client 객체 초기화
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name
        
        # 2. GenerationConfig를 새 SDK의 GenerateContentConfig로 설정
        self.config = types.GenerateContentConfig(
            temperature=temperature,
            response_mime_type="application/json",
        )
        
        self.prompts_dir = os.path.join(os.path.dirname(__file__), 'prompts')
        os.makedirs(self.prompts_dir, exist_ok=True)
        
    def _get_prompt(self, chunk_type: str) -> str:
        prompt_path = os.path.join(self.prompts_dir, f"{chunk_type}_prompt.txt")
        if os.path.exists(prompt_path):
            with open(prompt_path, 'r', encoding='utf-8') as f:
                return f.read()
        return "Analyze this chunk of source code and return a JSON map with 'summary' explaining its purpose."
        
    def analyze_chunk(self, chunk: CodeChunk, context_chunks: list[CodeChunk] = None) -> dict:
        prompt_template = self._get_prompt(chunk.chunk_type)
        
        # Designer 컨텍스트 추가
        context_section = ""
        if context_chunks:
            context_section = "\n\n=== UI Structure Context (from Designer.cs) ===\n"
            for ctx_chunk in context_chunks:
                context_section += f"\n--- {ctx_chunk.name} ---\n"
                context_section += f"{ctx_chunk.source_code}\n"
            context_section += "\n=== End of Designer Context ===\n"
        
        full_prompt = f"""
        {prompt_template}
        {context_section}
        
        Code:
        ```csharp
        {chunk.source_code}
        ```
        """
        
        max_retries = 3
        retry_delay = 60 # Start with 60 seconds if rate limited
        
        for attempt in range(max_retries + 1):
            try:
                # Add a 4 second delay to stay within 15 requests per minute
                time.sleep(4)
                
                # 3. 새 SDK의 generate_content 메서드 호출
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=full_prompt,
                    config=self.config
                )
                
                try:
                    text_response = response.text.strip()
                    
                    # 1단계: 마크다운 JSON 래퍼 제거
                    if text_response.startswith("```json"):
                        text_response = text_response[7:]
                    elif text_response.startswith("```"):
                        text_response = text_response[3:]
                    if text_response.endswith("```"):
                        text_response = text_response[:-3]
                    text_response = text_response.strip()
                    
                    try:
                        return json.loads(text_response)
                    except json.JSONDecodeError:
                        pass
                    
                    # 2단계: 텍스트에서 { ... } JSON 객체 추출 시도 (정규식)
                    import re
                    json_match = re.search(r'\{[\s\S]*\}', text_response)
                    if json_match:
                        try:
                            return json.loads(json_match.group())
                        except json.JSONDecodeError:
                            pass
                    
                    # 3단계: Gemini가 순수 텍스트를 반환했다면, 그것 자체를 summary로 사용
                    print(f"[WARN] Gemini returned non-JSON; using raw text as summary for: {chunk.name}")
                    return {"summary": text_response[:2000] if text_response else "분석 결과 없음"}
                    
                except Exception as parse_err:
                    print(f"Failed to process Gemini response for {chunk.name}: {parse_err}")
                    return {"summary": "Analysis failed", "error": str(parse_err)}
            except Exception as e:
                # 에러 메시지에 ResourceExhausted나 429가 포함되어 있으면 재시도
                if "ResourceExhausted" in str(type(e).__name__) or "429" in str(e):
                    if attempt < max_retries:
                        print(f"Rate limit exceeded. Waiting {retry_delay} seconds before retrying (Attempt {attempt + 1}/{max_retries})...")
                        time.sleep(retry_delay)
                        retry_delay *= 2  # Exponential backoff
                        continue
                print(f"API Error: {e}")
                return {"summary": "Analysis failed", "error": str(e)}
        
        return {"summary": "Analysis failed", "error": "Max retries exceeded"}