"""
Gemini Embedding API 사용 예시

공식 문서: https://ai.google.dev/gemini-api/docs/embeddings
"""

from google import genai
from google.genai import types
import numpy as np
from numpy.linalg import norm

# 1. 기본 임베딩 생성
def basic_embedding_example(api_key: str):
    """기본 임베딩 생성 예시"""
    client = genai.Client(api_key=api_key)
    
    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents="What is the meaning of life?"
    )
    
    print(f"임베딩 차원: {len(result.embeddings[0].values)}")
    print(f"임베딩 샘플: {result.embeddings[0].values[:5]}")


# 2. 배치 임베딩 생성
def batch_embedding_example(api_key: str):
    """여러 텍스트의 임베딩을 한 번에 생성"""
    client = genai.Client(api_key=api_key)
    
    texts = [
        "What is the meaning of life?",
        "What is the purpose of existence?",
        "How do I bake a cake?"
    ]
    
    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=texts
    )
    
    for i, embedding in enumerate(result.embeddings):
        print(f"텍스트 {i+1} 임베딩 차원: {len(embedding.values)}")


# 3. 작업 유형 지정 (성능 향상)
def task_type_example(api_key: str):
    """작업 유형을 지정하여 임베딩 최적화"""
    client = genai.Client(api_key=api_key)
    
    # 문서 검색용 임베딩
    doc_result = client.models.embed_content(
        model="gemini-embedding-001",
        contents="This is a document to be indexed.",
        config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT")
    )
    
    # 검색 쿼리용 임베딩
    query_result = client.models.embed_content(
        model="gemini-embedding-001",
        contents="Find relevant documents",
        config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY")
    )
    
    print(f"문서 임베딩 차원: {len(doc_result.embeddings[0].values)}")
    print(f"쿼리 임베딩 차원: {len(query_result.embeddings[0].values)}")


# 4. 임베딩 크기 제어 (저장공간 절약)
def dimension_control_example(api_key: str):
    """출력 차원을 제어하여 저장공간 절약"""
    client = genai.Client(api_key=api_key)
    
    # 768 차원 (권장)
    result_768 = client.models.embed_content(
        model="gemini-embedding-001",
        contents="What is the meaning of life?",
        config=types.EmbedContentConfig(output_dimensionality=768)
    )
    
    # 1536 차원
    result_1536 = client.models.embed_content(
        model="gemini-embedding-001",
        contents="What is the meaning of life?",
        config=types.EmbedContentConfig(output_dimensionality=1536)
    )
    
    # 3072 차원 (기본값)
    result_3072 = client.models.embed_content(
        model="gemini-embedding-001",
        contents="What is the meaning of life?"
    )
    
    print(f"768 차원: {len(result_768.embeddings[0].values)}")
    print(f"1536 차원: {len(result_1536.embeddings[0].values)}")
    print(f"3072 차원: {len(result_3072.embeddings[0].values)}")


# 5. 임베딩 정규화 (768, 1536 차원 필수)
def normalize_embedding_example(api_key: str):
    """768, 1536 차원 임베딩은 정규화 필요"""
    client = genai.Client(api_key=api_key)
    
    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents="What is the meaning of life?",
        config=types.EmbedContentConfig(output_dimensionality=768)
    )
    
    embedding_values = result.embeddings[0].values
    embedding_np = np.array(embedding_values)
    
    # 정규화
    normed_embedding = embedding_np / np.linalg.norm(embedding_np)
    
    print(f"원본 임베딩 길이: {len(embedding_values)}")
    print(f"정규화된 임베딩 노름: {np.linalg.norm(normed_embedding):.6f}")  # 1.0에 가까워야 함


# 6. 코사인 유사도 계산
def cosine_similarity_example(api_key: str):
    """두 텍스트의 유사도 계산"""
    from sklearn.metrics.pairwise import cosine_similarity
    
    client = genai.Client(api_key=api_key)
    
    texts = [
        "What is the meaning of life?",
        "What is the purpose of existence?",
        "How do I bake a cake?"
    ]
    
    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=texts,
        config=types.EmbedContentConfig(
            task_type="SEMANTIC_SIMILARITY",
            output_dimensionality=768
        )
    )
    
    # 임베딩 추출 및 정규화
    embeddings = []
    for emb in result.embeddings:
        emb_np = np.array(emb.values)
        normed = emb_np / np.linalg.norm(emb_np)
        embeddings.append(normed)
    
    # 코사인 유사도 계산
    similarity_matrix = cosine_similarity(embeddings)
    
    print("코사인 유사도 매트릭스:")
    for i, text1 in enumerate(texts):
        for j, text2 in enumerate(texts):
            print(f"{text1[:30]}... vs {text2[:30]}... : {similarity_matrix[i][j]:.4f}")


# 7. 코드 검색용 임베딩
def code_retrieval_example(api_key: str):
    """코드 검색에 최적화된 임베딩"""
    client = genai.Client(api_key=api_key)
    
    # 코드 블록 (문서로 저장)
    code_snippet = """
    public void SaveUser(User user) {
        if (user == null) throw new ArgumentNullException();
        _repository.Save(user);
    }
    """
    
    doc_result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=code_snippet,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=768
        )
    )
    
    # 자연어 쿼리 (검색 시)
    query = "사용자를 저장하는 메서드 찾아줘"
    
    query_result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=query,
        config=types.EmbedContentConfig(
            task_type="CODE_RETRIEVAL_QUERY",
            output_dimensionality=768
        )
    )
    
    print(f"코드 임베딩 차원: {len(doc_result.embeddings[0].values)}")
    print(f"쿼리 임베딩 차원: {len(query_result.embeddings[0].values)}")


# 8. Tirra 프로젝트 실전 예시
def tirra_example(api_key: str):
    """Tirra 프로젝트에서 사용하는 방식"""
    client = genai.Client(api_key=api_key)
    
    # C# 코드 청크
    code_chunk = """
    /// <summary>
    /// 로그인 버튼 클릭 이벤트
    /// </summary>
    private void btnLogin_Click(object sender, EventArgs e)
    {
        string username = txtUsername.Text;
        string password = txtPassword.Text;
        
        if (ValidateUser(username, password))
        {
            FormMain mainForm = new FormMain();
            mainForm.ShowDialog();
            this.Close();
        }
        else
        {
            MessageBox.Show("로그인 실패");
        }
    }
    """
    
    # 임베딩 생성 (문서 저장용)
    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=code_chunk,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=768
        )
    )
    
    embedding = result.embeddings[0].values
    embedding_np = np.array(embedding)
    normed_embedding = embedding_np / np.linalg.norm(embedding_np)
    
    print(f"임베딩 차원: {len(normed_embedding)}")
    print(f"정규화 확인: {np.linalg.norm(normed_embedding):.6f}")
    print(f"PostgreSQL 저장 준비 완료")
    
    # PostgreSQL에 저장할 형태
    # INSERT INTO code_embeddings (chunk_id, embedding, model)
    # VALUES (1, normed_embedding.tolist(), 'gemini-embedding-001')


if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        print("GEMINI_API_KEY 환경 변수를 설정하세요.")
        exit(1)
    
    print("=== 1. 기본 임베딩 생성 ===")
    basic_embedding_example(api_key)
    
    print("\n=== 2. 배치 임베딩 생성 ===")
    batch_embedding_example(api_key)
    
    print("\n=== 3. 작업 유형 지정 ===")
    task_type_example(api_key)
    
    print("\n=== 4. 임베딩 크기 제어 ===")
    dimension_control_example(api_key)
    
    print("\n=== 5. 임베딩 정규화 ===")
    normalize_embedding_example(api_key)
    
    print("\n=== 6. 코사인 유사도 계산 ===")
    cosine_similarity_example(api_key)
    
    print("\n=== 7. 코드 검색용 임베딩 ===")
    code_retrieval_example(api_key)
    
    print("\n=== 8. Tirra 프로젝트 실전 예시 ===")
    tirra_example(api_key)
