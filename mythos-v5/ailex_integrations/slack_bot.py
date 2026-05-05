"""
AILEX Integrations — slack_bot.py
Slack bot: access AILEX Pilot from Slack workspace.
"""
from __future__ import annotations

import os
import sys
from typing import Any, Optional

_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)


def run_bot(pilot: Any = None) -> None:
    token      = os.getenv("SLACK_BOT_TOKEN", "")
    app_token  = os.getenv("SLACK_APP_TOKEN", "")
    if not token or not app_token:
        print("Set SLACK_BOT_TOKEN and SLACK_APP_TOKEN to run the Slack bot.")
        return

    try:
        from slack_bolt import App
        from slack_bolt.adapter.socket_mode import SocketModeHandler
    except ImportError:
        print("Install: pip install slack-bolt")
        return

    if pilot is None:
        from ailex_pilot.pipeline import PilotPipeline
        pilot = PilotPipeline(demo=not os.getenv("ANTHROPIC_API_KEY"))

    slack_app = App(token=token)

    @slack_app.message("ailex")
    def handle_ailex(message, say):
        text = message.get("text", "").replace("ailex", "").strip()
        if not text:
            say("Hi! Ask me anything: `ailex fix the broken login`")
            return
        say(f":hourglass: Processing: _{text}_")
        try:
            result = pilot.process(text, include_context=False, run_code=False, fmt="concise")
            reply  = result.get("report", result.get("error", ""))
            reply += f"\n💰 `${result.get('cost_usd', 0):.4f}` | ⏱ `{result.get('duration_s', 0)}s`"
        except Exception as e:
            reply = f"Error: {e}"
        say(reply[:3000])

    @slack_app.command("/ailex-cost")
    def cost_cmd(ack, say):
        ack()
        say(f"```{pilot.cost_report()}```")

    @slack_app.command("/ailex-context")
    def context_cmd(ack, say):
        ack()
        say(f"```{pilot.project_summary()[:2000]}```")

    print(f"AILEX Slack bot running… (mode: {'REAL' if pilot.real_api else 'DEMO'})")
    SocketModeHandler(slack_app, app_token).start()


if __name__ == "__main__":
    run_bot()
