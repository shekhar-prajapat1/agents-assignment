"""
Intelligent interruption filtering for LiveKit agents.

This module provides context-aware filtering to distinguish between passive
acknowledgements (filler words like "yeah", "ok") and active interruptions
(commands like "wait", "stop") based on whether the agent is currently speaking.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List


@dataclass
class InterruptionConfig:
    """Configuration for intelligent interruption filtering.
    
    Attributes:
        ignore_words: List of filler words to ignore when agent is speaking.
            These words are considered passive acknowledgements.
        interruption_words: List of words that always trigger interruption,
            regardless of agent state. These are active commands.
        enabled: Whether the interruption filter is enabled.
        min_word_count: Minimum number of words to consider for filtering.
            Single-word utterances matching ignore_words will be filtered.
    """
    
    ignore_words: List[str] = field(default_factory=lambda: [
        "yeah", "ok", "okay", "hmm", "uh-huh", "right", "mhm", "aha",
        "yep", "yup", "sure", "gotcha", "alright", "mm-hmm", "uh", "um"
    ])
    
    interruption_words: List[str] = field(default_factory=lambda: [
        "wait", "stop", "no", "hold on", "hold", "pause", "but"
    ])
    
    enabled: bool = True
    min_word_count: int = 1


class InterruptionFilter:
    """Intelligent interruption filter for agent conversations.
    
    This filter implements context-aware logic to determine whether user input
    should trigger an interruption based on:
    1. Whether the agent is currently speaking
    2. The content of the user's utterance (filler vs. command words)
    3. Mixed input detection (e.g., "yeah but wait")
    """
    
    def __init__(self, config: InterruptionConfig | None = None) -> None:
        """Initialize the interruption filter.
        
        Args:
            config: Configuration for the filter. If None, uses default config.
        """
        self.config = config or InterruptionConfig()
        
        # Pre-compile word sets for faster lookup (case-insensitive)
        self._ignore_words_set = {word.lower() for word in self.config.ignore_words}
        self._interruption_words_set = {word.lower() for word in self.config.interruption_words}
    
    def should_ignore_transcript(
        self,
        transcript: str,
        agent_is_speaking: bool
    ) -> bool:
        """Determine if a transcript should be ignored (not trigger interruption).
        
        Core logic matrix:
        - Agent speaking + filler word only -> IGNORE (return True)
        - Agent speaking + interruption word -> PROCESS (return False)
        - Agent silent + any input -> PROCESS (return False)
        - Agent speaking + mixed input -> PROCESS (return False)
        
        Args:
            transcript: The user's speech transcript.
            agent_is_speaking: Whether the agent is currently speaking.
            
        Returns:
            True if the transcript should be ignored (no interruption),
            False if it should be processed (allow interruption).
        """
        if not self.config.enabled:
            return False
        
        # If agent is not speaking, always process the input
        if not agent_is_speaking:
            return False
        
        # Clean and normalize the transcript
        transcript = transcript.strip().lower()
        
        if not transcript:
            return True  # Empty transcript, ignore
        
        # Check if transcript contains any interruption words
        # If yes, always allow interruption
        if self.contains_interruption_word(transcript):
            return False
        
        # Check if transcript is filler-only
        # If yes and agent is speaking, ignore it
        if self.is_filler_only(transcript):
            return True
        
        # Default: process the input (don't ignore)
        return False
    
    def contains_interruption_word(self, transcript: str) -> bool:
        """Check if transcript contains any active interruption words.
        
        Args:
            transcript: The user's speech transcript (should be lowercase).
            
        Returns:
            True if transcript contains interruption words, False otherwise.
        """
        # Split into words and check each one
        words = self._extract_words(transcript)
        
        # Check for exact word matches
        for word in words:
            if word in self._interruption_words_set:
                return True
        
        # Check for multi-word phrases
        for phrase in self.config.interruption_words:
            if len(phrase.split()) > 1 and phrase.lower() in transcript:
                return True
        
        return False
    
    def is_filler_only(self, transcript: str) -> bool:
        """Check if transcript contains only filler words.
        
        Args:
            transcript: The user's speech transcript (should be lowercase).
            
        Returns:
            True if transcript contains only filler words, False otherwise.
        """
        words = self._extract_words(transcript)
        
        if not words:
            return True
        
        # Check if all words are in the ignore list
        for word in words:
            # Direct match
            if word in self._ignore_words_set:
                continue
            # Treat 'okay' as a synonym for 'ok' if 'ok' is in the ignore set
            if word == "okay" and "ok" in self._ignore_words_set:
                continue
            # Any other word not in ignore set means it's not filler-only
            return False
        
        return True
    
    def _extract_words(self, transcript: str) -> List[str]:
        """Extract words from transcript, removing punctuation.
        
        Args:
            transcript: The transcript text.
            
        Returns:
            List of words (lowercase, no punctuation).
        """
        # Remove punctuation and split into words
        # Keep hyphens for words like "uh-huh", "mm-hmm"
        words = re.findall(r'\b[\w-]+\b', transcript.lower())
        return words
    
    def update_config(self, config: InterruptionConfig) -> None:
        """Update the filter configuration.
        
        Args:
            config: New configuration to apply.
        """
        self.config = config
        self._ignore_words_set = {word.lower() for word in self.config.ignore_words}
        self._interruption_words_set = {word.lower() for word in self.config.interruption_words}
