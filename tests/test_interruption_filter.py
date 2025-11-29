"""
Unit tests for the intelligent interruption filter.

Tests the core logic of distinguishing between filler words and active interruptions
based on agent speaking state.
"""

import pytest

from livekit.agents.voice.interruption_filter import InterruptionConfig, InterruptionFilter


class TestInterruptionFilter:
    """Test suite for InterruptionFilter class."""

    def test_ignore_filler_when_speaking(self):
        """Test that filler words are ignored when agent is speaking."""
        config = InterruptionConfig(
            ignore_words=["yeah", "ok", "hmm"],
            interruption_words=["wait", "stop"],
        )
        filter = InterruptionFilter(config)

        # Agent is speaking, user says filler word
        assert filter.should_ignore_transcript("yeah", agent_is_speaking=True) is True
        assert filter.should_ignore_transcript("ok", agent_is_speaking=True) is True
        assert filter.should_ignore_transcript("hmm", agent_is_speaking=True) is True
        assert filter.should_ignore_transcript("Yeah okay", agent_is_speaking=True) is True

    def test_process_filler_when_silent(self):
        """Test that filler words are processed when agent is silent."""
        config = InterruptionConfig(
            ignore_words=["yeah", "ok", "hmm"],
            interruption_words=["wait", "stop"],
        )
        filter = InterruptionFilter(config)

        # Agent is silent, user says filler word
        assert filter.should_ignore_transcript("yeah", agent_is_speaking=False) is False
        assert filter.should_ignore_transcript("ok", agent_is_speaking=False) is False
        assert filter.should_ignore_transcript("hmm", agent_is_speaking=False) is False

    def test_always_interrupt_on_command(self):
        """Test that interruption words always trigger interruption."""
        config = InterruptionConfig(
            ignore_words=["yeah", "ok", "hmm"],
            interruption_words=["wait", "stop", "no"],
        )
        filter = InterruptionFilter(config)

        # Agent is speaking, user says interruption word
        assert filter.should_ignore_transcript("wait", agent_is_speaking=True) is False
        assert filter.should_ignore_transcript("stop", agent_is_speaking=True) is False
        assert filter.should_ignore_transcript("no", agent_is_speaking=True) is False

        # Agent is silent, user says interruption word
        assert filter.should_ignore_transcript("wait", agent_is_speaking=False) is False
        assert filter.should_ignore_transcript("stop", agent_is_speaking=False) is False

    def test_mixed_input_detection(self):
        """Test that mixed input like 'yeah wait' triggers interruption."""
        config = InterruptionConfig(
            ignore_words=["yeah", "ok", "hmm"],
            interruption_words=["wait", "stop", "but"],
        )
        filter = InterruptionFilter(config)

        # Mixed input with interruption word
        assert filter.should_ignore_transcript("yeah wait", agent_is_speaking=True) is False
        assert filter.should_ignore_transcript("ok but", agent_is_speaking=True) is False
        assert filter.should_ignore_transcript("yeah okay but wait", agent_is_speaking=True) is False

    def test_case_insensitive_matching(self):
        """Test that word matching is case-insensitive."""
        config = InterruptionConfig(
            ignore_words=["yeah", "ok"],
            interruption_words=["wait", "stop"],
        )
        filter = InterruptionFilter(config)

        # Test case variations
        assert filter.should_ignore_transcript("YEAH", agent_is_speaking=True) is True
        assert filter.should_ignore_transcript("Yeah", agent_is_speaking=True) is True
        assert filter.should_ignore_transcript("OK", agent_is_speaking=True) is True
        assert filter.should_ignore_transcript("WAIT", agent_is_speaking=True) is False
        assert filter.should_ignore_transcript("Stop", agent_is_speaking=True) is False

    def test_empty_transcript(self):
        """Test handling of empty transcripts."""
        config = InterruptionConfig()
        filter = InterruptionFilter(config)

        assert filter.should_ignore_transcript("", agent_is_speaking=True) is True
        assert filter.should_ignore_transcript("   ", agent_is_speaking=True) is True

    def test_non_filler_words_when_speaking(self):
        """Test that non-filler words are not ignored when agent is speaking."""
        config = InterruptionConfig(
            ignore_words=["yeah", "ok"],
            interruption_words=["wait", "stop"],
        )
        filter = InterruptionFilter(config)

        # Regular speech should not be ignored
        assert filter.should_ignore_transcript("hello", agent_is_speaking=True) is False
        assert filter.should_ignore_transcript("what did you say", agent_is_speaking=True) is False
        assert filter.should_ignore_transcript("I have a question", agent_is_speaking=True) is False

    def test_contains_interruption_word(self):
        """Test the contains_interruption_word method."""
        config = InterruptionConfig(
            interruption_words=["wait", "stop", "hold on"],
        )
        filter = InterruptionFilter(config)

        assert filter.contains_interruption_word("wait") is True
        assert filter.contains_interruption_word("please wait") is True
        assert filter.contains_interruption_word("hold on") is True
        assert filter.contains_interruption_word("yeah ok") is False

    def test_is_filler_only(self):
        """Test the is_filler_only method."""
        config = InterruptionConfig(
            ignore_words=["yeah", "ok", "hmm", "uh-huh"],
        )
        filter = InterruptionFilter(config)

        assert filter.is_filler_only("yeah") is True
        assert filter.is_filler_only("yeah ok") is True
        assert filter.is_filler_only("uh-huh hmm") is True
        assert filter.is_filler_only("yeah hello") is False
        assert filter.is_filler_only("hello") is False

    def test_disabled_filter(self):
        """Test that filter does nothing when disabled."""
        config = InterruptionConfig(
            ignore_words=["yeah", "ok"],
            interruption_words=["wait", "stop"],
            enabled=False,
        )
        filter = InterruptionFilter(config)

        # When disabled, should never ignore
        assert filter.should_ignore_transcript("yeah", agent_is_speaking=True) is False
        assert filter.should_ignore_transcript("ok", agent_is_speaking=True) is False
        assert filter.should_ignore_transcript("wait", agent_is_speaking=True) is False

    def test_update_config(self):
        """Test updating filter configuration."""
        config1 = InterruptionConfig(
            ignore_words=["yeah"],
            interruption_words=["wait"],
        )
        filter = InterruptionFilter(config1)

        assert filter.should_ignore_transcript("yeah", agent_is_speaking=True) is True
        assert filter.should_ignore_transcript("ok", agent_is_speaking=True) is False

        # Update config
        config2 = InterruptionConfig(
            ignore_words=["yeah", "ok"],
            interruption_words=["wait"],
        )
        filter.update_config(config2)

        assert filter.should_ignore_transcript("yeah", agent_is_speaking=True) is True
        assert filter.should_ignore_transcript("ok", agent_is_speaking=True) is True

    def test_multi_word_interruption_phrases(self):
        """Test multi-word interruption phrases like 'hold on'."""
        config = InterruptionConfig(
            ignore_words=["yeah"],
            interruption_words=["wait", "hold on", "stop"],
        )
        filter = InterruptionFilter(config)

        assert filter.contains_interruption_word("hold on") is True
        assert filter.contains_interruption_word("please hold on a second") is True
        assert filter.should_ignore_transcript("hold on", agent_is_speaking=True) is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
