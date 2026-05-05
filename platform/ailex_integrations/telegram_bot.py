"""
AILEX Integrations — telegram_bot.py
Telegram bot: access AILEX Pilot from mobile via Telegram.
"""
from __future__ import annotations

import os
import sys
from typing import Any, Optional

_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)


def run_bot(token: Optional[str] = None, pilot: Any = None) -> None:
    token = token or os.getenv("TELEGRAM_BOT_TOKEN", "")
    if not token:
        print("Set TELEGRAM_BOT_TOKEN to run the Telegram bot.")
        return

    try:
        from telegram import Update
        from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
    except ImportError:
        print("Install: pip install python-telegram-bot")
        return

    if pilot is None:
        from ailex_pilot.pipeline import PilotPipeline
        pilot = PilotPipeline(demo=not os.getenv("ANTHROPIC_API_KEY"))

    async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
        await update.message.reply_text(
            "AILEX Pilot — send me any software engineering request.\n"
            "Commands: /context /cost /sessions /bench"
        )

    async def handle_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
        text = update.message.text or ""
        if not text:
            return
        await update.message.reply_text("Processing…")
        try:
            result = pilot.process(text, include_context=False, run_code=False, fmt="concise")
            reply  = result.get("report", result.get("error", "No response"))
            reply += f"\n\n💰 Cost: ${result.get('cost_usd', 0):.4f} | ⏱ {result.get('duration_s', 0)}s"
        except Exception as e:
            reply = f"Error: {e}"
        await update.message.reply_text(reply[:4096])

    async def cost_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
        await update.message.reply_text(pilot.cost_report()[:4096])

    async def context_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
        await update.message.reply_text(pilot.project_summary()[:4096])

    async def sessions_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
        await update.message.reply_text(pilot.memory.summary()[:4096])

    async def bench_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
        await update.message.reply_text("Running benchmarks…")
        result = pilot.run_benchmark(demo=True)
        await update.message.reply_text(result[:4096])

    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start",    start))
    app.add_handler(CommandHandler("cost",     cost_cmd))
    app.add_handler(CommandHandler("context",  context_cmd))
    app.add_handler(CommandHandler("sessions", sessions_cmd))
    app.add_handler(CommandHandler("bench",    bench_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print(f"AILEX Telegram bot running… (mode: {'REAL' if pilot.real_api else 'DEMO'})")
    app.run_polling()


if __name__ == "__main__":
    run_bot()
