"""DB 연결 테스트 스크립트"""
import os
from dotenv import load_dotenv

load_dotenv()

print("=== DB 연결 테스트 ===")
print(f"DB_HOST: {os.getenv('DB_HOST')}")
print(f"DB_PORT: {os.getenv('DB_PORT')}")
print(f"DB_NAME: {os.getenv('DB_NAME')}")
print(f"DB_USER: {os.getenv('DB_USER')}")

try:
    import psycopg2
    print("\n✅ psycopg2 import 성공")
    
    conn = psycopg2.connect(
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT'),
        database=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASS')
    )
    print("✅ DB 연결 성공")
    
    cur = conn.cursor()
    
    # 테이블 구조 확인
    cur.execute("""
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_name = 'code_chunks'
        ORDER BY ordinal_position
    """)
    columns = cur.fetchall()
    print(f"\n📋 code_chunks 테이블 구조:")
    for col in columns:
        print(f"  - {col[0]}: {col[1]}")
    
    # 레코드 수 확인
    cur.execute("SELECT COUNT(*) FROM code_chunks")
    count = cur.fetchone()[0]
    print(f"\n✅ code_chunks 테이블 레코드 수: {count}")
    
    # 샘플 데이터 조회 (첫 번째 컬럼 사용)
    cur.execute("""
        SELECT * FROM code_chunks LIMIT 2
    """)
    rows = cur.fetchall()
    print(f"\n샘플 데이터 (최대 2개):")
    for i, row in enumerate(rows, 1):
        print(f"\n레코드 {i}:")
        for j, col in enumerate(columns):
            value = str(row[j])[:100] if row[j] else "NULL"
            print(f"  {col[0]}: {value}")
    
    cur.close()
    conn.close()
    print("\n✅ 모든 테스트 통과!")
    
except Exception as e:
    print(f"\n❌ 오류 발생: {e}")
    import traceback
    traceback.print_exc()
