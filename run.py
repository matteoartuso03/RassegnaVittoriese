"""Esecuzione: python run.py [fetch|analyze|review|all]"""
import asyncio, sys
from common import load_config
import fetch, analyze, review


def main():
    passo = sys.argv[1] if len(sys.argv) > 1 else "all"
    chat = None
    if passo in ("fetch", "all") and sys.stdin.isatty():
        predefinita = load_config()["telegram"]["chat"]
        chat = input(f"Link della chat Telegram [{predefinita}]: ").strip() or None
    if passo in ("fetch", "all"):
        asyncio.run(fetch.fetch(chat))
    if passo in ("analyze", "all"):
        analyze.analyze()
    if passo in ("review", "all"):
        review.build()


if __name__ == "__main__":
    main()
