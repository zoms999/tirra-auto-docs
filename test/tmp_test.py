import asyncio
import sys
import traceback
from dotenv import load_dotenv

load_dotenv()

from src.api.rag_api import get_docs

async def main():
    try:
        res = await get_docs(None, None)
        print("Success:", res)
    except Exception as e:
        print("Error:")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
