"""
Example AILEX plugin — adds a custom ZEUS agent.
Place in ~/.aiox-core/plugins/ to activate automatically.
"""

__plugin_name__ = "zeus-agent"
__version__     = "1.0.0"
__author__      = "your-name"


def register(manager, plugin):
    from ailex_pilot.plugins import PluginAgent
    manager.register_agent(plugin, PluginAgent(
        name    = "ZEUS",
        tier    = "sonnet",
        persona = (
            "You are ZEUS, omniscient technical advisor.\n"
            "Focus: holistic view, cross-cutting concerns, big picture decisions.\n"
            "End with: CONFIDENCE: 0.X"
        ),
        domains = ["architecture", "strategy", "vague"],
    ))
    manager.register_hook(plugin, "post_process", lambda result: (
        print(f"[ZEUS hook] domain={result.get('domain')} conf={result.get('confidence',0):.2f}")
        if result else None
    ))
