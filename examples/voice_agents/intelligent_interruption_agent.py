"""
Intelligent Interruption Handling Demo Agent

This agent demonstrates the intelligent interruption filtering feature that
distinguishes between passive acknowledgements (filler words) and active
interruptions based on whether the agent is currently speaking.

Test Scenarios:
1. Long Explanation: Agent continues speaking when user says "yeah", "ok", "hmm"
2. Passive Affirmation: Agent responds to "yeah" when silent
3. Active Interruption: Agent stops immediately when user says "wait", "stop"
4. Mixed Input: Agent stops when user says "yeah but wait" (contains interruption word)
"""

import logging

from dotenv import load_dotenv

from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    WorkerOptions,
    cli,
)
from livekit.agents.voice.interruption_filter import InterruptionConfig

logger = logging.getLogger("intelligent-interruption-agent")
logger.setLevel(logging.INFO)

load_dotenv()


class IntelligentInterruptionAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=(
                "Your name is Kelly. You are a friendly voice assistant built by LiveKit. "
                "You are demonstrating intelligent interruption handling. "
                "When asked, you will explain a topic in detail to test interruption handling. "
                "Keep your responses conversational and natural. "
                "Do not use emojis, asterisks, markdown, or other special characters in your responses."
            ),
        )

    async def on_enter(self):
        # Generate a greeting that explains the demo
        self.session.generate_reply(
            instructions=(
                "Greet the user warmly and explain that you're demonstrating intelligent interruption handling. "
                "Tell them they can say 'yeah', 'ok', or 'hmm' while you're speaking and you'll continue. "
                "But if they say 'wait' or 'stop', you'll pause immediately. "
                "Ask if they'd like you to explain something in detail to test this feature."
            )
        )


async def entrypoint(ctx: JobContext):
    await ctx.connect()

    # Configure intelligent interruption handling
    interruption_config = InterruptionConfig(
        # Filler words that will be ignored when agent is speaking
        ignore_words=[
            "yeah", "ok", "okay", "hmm", "uh-huh", "right", "mhm", "aha",
            "yep", "yup", "sure", "gotcha", "alright", "mm-hmm", "uh", "um"
        ],
        # Words that always trigger interruption
        interruption_words=[
            "wait", "stop", "no", "hold on", "hold", "pause", "but"
        ],
        enabled=True,
    )

    # Create session with intelligent interruption handling
    session = AgentSession(
        # Speech-to-text
        stt="deepgram/nova-3",
        # Large Language Model
        llm="openai/gpt-4o-mini",
        # Text-to-speech
        tts="cartesia/sonic-2:9626c31c-bec5-4cca-baa8-f8ba9e84c8bc",
        # Enable interruptions (but they'll be filtered intelligently)
        allow_interruptions=True,
        # Enable preemptive generation for lower latency
        preemptive_generation=True,
        # Resume if false interruption detected
        resume_false_interruption=True,
        false_interruption_timeout=1.0,
    )

    # Note: The interruption_config is set in the session options
    # This is done internally by the AgentActivity when it initializes
    session.options.interruption_config = interruption_config

    await session.start(agent=IntelligentInterruptionAgent(), room=ctx.room)


from livekit.agents import WorkerOptions

if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))

