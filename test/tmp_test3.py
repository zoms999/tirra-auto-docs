import asyncio
import sys
import traceback
from dotenv import load_dotenv

load_dotenv()

from src.api.rag_api import get_docs

async def main():
    try:
        res = await get_docs(None, None)
        print("Success")
    except Exception:
        pass

if __name__ == "__main__":
    with open("err.txt", "w") as f:
        sys.stderr = f
        asyncio.run(main())
