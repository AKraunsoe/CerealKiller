import asyncio
from .parser import parse_csv

def main() -> None:
    asyncio.run(parse_csv())
