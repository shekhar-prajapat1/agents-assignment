from livekit.agents import AgentSession
from livekit.agents.voice.agent_session import AgentSessionOptions

print("Checking AgentSessionOptions fields:")
print(AgentSessionOptions.__annotations__.keys())

session = AgentSession()
print("\nSession options keys:")
print(session.options.__dict__.keys())

if hasattr(session.options, 'interruption_config'):
    print("\nSUCCESS: interruption_config exists")
else:
    print("\nFAILURE: interruption_config MISSING")
