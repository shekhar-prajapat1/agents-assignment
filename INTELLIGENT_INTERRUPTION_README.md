# LiveKit Intelligent Interruption Handling

## Overview

This implementation adds intelligent interruption handling to the LiveKit agents framework. The system distinguishes between **passive acknowledgements** (filler words like "yeah", "ok", "hmm") and **active interruptions** (commands like "wait", "stop") based on whether the agent is currently speaking.

## Key Features

✅ **Context-Aware Filtering**: Filters filler words only when the agent is speaking  
✅ **Configurable Word Lists**: Easily customize ignore and interruption words  
✅ **Semantic Interruption Detection**: Handles mixed input like "yeah but wait"  
✅ **No VAD Modification**: Implemented as a logic layer, not modifying low-level VAD  
✅ **Real-Time Performance**: Minimal latency impact with simple string matching  
✅ **Backward Compatible**: Can be disabled, maintains existing behavior  

## Implementation Details

### Core Components

#### 1. `interruption_filter.py`
Located at: `livekit-agents/livekit/agents/voice/interruption_filter.py`

**Classes:**
- `InterruptionConfig`: Configuration dataclass for filter settings
  - `ignore_words`: List of filler words to ignore when agent is speaking
  - `interruption_words`: List of words that always trigger interruption
  - `enabled`: Boolean to enable/disable the filter
  - `min_word_count`: Minimum word count for filtering

- `InterruptionFilter`: Main filter class implementing the logic
  - `should_ignore_transcript()`: Core method determining if transcript should be ignored
  - `contains_interruption_word()`: Checks for active interruption words
  - `is_filler_only()`: Checks if transcript contains only filler words

#### 2. Integration in `agent_activity.py`
Modified: `livekit-agents/livekit/agents/voice/agent_activity.py`

- Imported `InterruptionFilter` and `InterruptionConfig`
- Added `_interruption_filter` instance to `AgentActivity.__init__`
- Modified `on_end_of_turn()` method to check transcripts before processing
- Tracks agent speaking state via `_current_speech` status

#### 3. Configuration in `agent_session.py`
Modified: `livekit-agents/livekit/agents/voice/agent_session.py`

- Added `interruption_config` field to `AgentSessionOptions` dataclass
- Allows users to customize filter configuration per session

### Logic Matrix

| User Input | Agent State | Behavior |
|------------|-------------|----------|
| "Yeah / Ok / Hmm" | Speaking | **IGNORE** - Agent continues without pause |
| "Wait / Stop / No" | Speaking | **INTERRUPT** - Agent stops immediately |
| "Yeah / Ok / Hmm" | Silent | **RESPOND** - Agent treats as valid input |
| "Start / Hello" | Silent | **RESPOND** - Normal conversation |
| "Yeah but wait" | Speaking | **INTERRUPT** - Contains command word |

## Usage

### Basic Usage with Demo Agent

```bash
cd c:\agents-assignment\examples\voice_agents
python intelligent_interruption_agent.py dev
```

### Custom Configuration

```python
from livekit.agents import AgentSession
from livekit.agents.voice.interruption_filter import InterruptionConfig

# Create custom configuration
interruption_config = InterruptionConfig(
    ignore_words=["yeah", "ok", "hmm", "uh-huh", "right"],
    interruption_words=["wait", "stop", "no", "hold on"],
    enabled=True,
)

# Create session with configuration
session = AgentSession(
    stt="deepgram/nova-3",
    llm="openai/gpt-4o-mini",
    tts="cartesia/sonic-2",
    vad="silero",
    allow_interruptions=True,
)

# Set the configuration
session.options.interruption_config = interruption_config

await session.start(agent=MyAgent(), room=ctx.room)
```

## Testing

### Unit Tests

Run the unit tests:
```bash
python -m pytest tests/test_interruption_filter.py -v
```

Test coverage includes:
- ✅ Ignoring filler words when agent is speaking
- ✅ Processing filler words when agent is silent
- ✅ Always interrupting on command words
- ✅ Mixed input detection ("yeah but wait")
- ✅ Case-insensitive matching
- ✅ Empty transcript handling
- ✅ Multi-word phrases ("hold on")
- ✅ Filter enable/disable functionality

### Manual Testing Scenarios

**Scenario 1: Long Explanation**
- Agent explains a topic in detail
- User says "yeah", "okay", "hmm" while agent talks
- ✅ Expected: Agent continues without interruption

**Scenario 2: Passive Affirmation**
- Agent asks "Are you ready?" and goes silent
- User says "Yeah"
- ✅ Expected: Agent processes "Yeah" and proceeds

**Scenario 3: Active Interruption**
- Agent is speaking
- User says "Wait" or "Stop"
- ✅ Expected: Agent stops immediately

**Scenario 4: Mixed Input**
- Agent is speaking
- User says "Yeah okay but wait"
- ✅ Expected: Agent stops (contains "but" and "wait")

## Files Modified/Created

### New Files
- `livekit-agents/livekit/agents/voice/interruption_filter.py` - Core filter implementation
- `examples/voice_agents/intelligent_interruption_agent.py` - Demo agent
- `tests/test_interruption_filter.py` - Unit tests
- `INTELLIGENT_INTERRUPTION_README.md` - This documentation

### Modified Files
- `livekit-agents/livekit/agents/voice/agent_activity.py` - Integration point
- `livekit-agents/livekit/agents/voice/agent_session.py` - Configuration support

## Configuration Options

### Default Ignore Words
```python
["yeah", "ok", "okay", "hmm", "uh-huh", "right", "mhm", "aha",
 "yep", "yup", "sure", "gotcha", "alright", "mm-hmm", "uh", "um"]
```

### Default Interruption Words
```python
["wait", "stop", "no", "hold on", "hold", "pause", "but"]
```

### Customization
You can easily customize these lists based on your use case:
- Add language-specific filler words
- Add domain-specific interruption commands
- Adjust for different conversation styles

## Performance

- **Latency**: < 1ms per transcript check (simple string matching)
- **Memory**: Minimal overhead (pre-compiled word sets)
- **CPU**: Negligible impact on agent performance

## Limitations & Future Enhancements

### Current Limitations
- Language-specific: Default word lists are English-only
- Simple matching: Uses exact word matching, not semantic understanding
- Manual testing required: Automated voice testing not yet implemented

### Potential Enhancements
- Multi-language support with language-specific word lists
- ML-based intent classification for more sophisticated filtering
- Confidence scoring for ambiguous cases
- Dynamic word list learning from user interactions

## Troubleshooting

### Filter Not Working
1. Check that `interruption_config` is set on session options
2. Verify `enabled=True` in configuration
3. Check logs for "Filtering interruption" messages

### Agent Still Interrupting on Filler Words
1. Ensure word is in `ignore_words` list
2. Check case sensitivity (should be lowercase in config)
3. Verify agent is actually speaking when user says filler word

### Agent Not Interrupting on Commands
1. Ensure word is in `interruption_words` list
2. Check for typos in configuration
3. Verify `allow_interruptions=True` in session

## Contributing

To extend this implementation:
1. Add new word lists for different languages in `InterruptionConfig`
2. Implement custom filtering logic by extending `InterruptionFilter`
3. Add more test cases in `test_interruption_filter.py`

## License

This implementation follows the same license as the LiveKit agents framework.
