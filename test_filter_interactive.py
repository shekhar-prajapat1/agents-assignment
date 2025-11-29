"""
Interactive test script for the intelligent interruption filter.
Run this to manually test different inputs and see how the filter responds.
"""

from livekit.agents.voice.interruption_filter import InterruptionConfig, InterruptionFilter


def main():
    print("=" * 60)
    print("Interactive Interruption Filter Test")
    print("=" * 60)
    print()
    
    # Create filter with default configuration
    config = InterruptionConfig(
        ignore_words=["yeah", "ok", "hmm", "uh-huh"],
        interruption_words=["wait", "stop", "no", "but"],
    )
    filter_obj = InterruptionFilter(config)
    
    print("Configuration:")
    print(f"  Ignore words: {config.ignore_words}")
    print(f"  Interruption words: {config.interruption_words}")
    print()
    print("=" * 60)
    print()
    
    print("Instructions:")
    print("  - Type a phrase to test")
    print("  - Type 'speaking' or 'silent' to change agent state")
    print("  - Type 'quit' to exit")
    print()
    
    agent_is_speaking = True
    
    while True:
        # Show current state
        state = "SPEAKING" if agent_is_speaking else "SILENT"
        print(f"\n[Agent is {state}]")
        
        # Get user input
        user_input = input("Enter test phrase: ").strip()
        
        if not user_input:
            continue
            
        if user_input.lower() == 'quit':
            print("Goodbye!")
            break
            
        if user_input.lower() == 'speaking':
            agent_is_speaking = True
            print("✓ Agent state changed to SPEAKING")
            continue
            
        if user_input.lower() == 'silent':
            agent_is_speaking = False
            print("✓ Agent state changed to SILENT")
            continue
        
        # Test the filter
        should_ignore = filter_obj.should_ignore_transcript(user_input, agent_is_speaking)
        
        # Show results
        print()
        print("-" * 60)
        print(f"Input: '{user_input}'")
        print(f"Agent State: {state}")
        print(f"Should Ignore: {should_ignore}")
        
        if should_ignore:
            print("→ Result: ✅ FILTERED (Agent continues speaking)")
        else:
            print("→ Result: ❌ NOT FILTERED (Agent processes input)")
        
        # Additional info
        is_filler = filter_obj.is_filler_only(user_input)
        has_interruption = filter_obj.contains_interruption_word(user_input)
        
        print(f"\nDetails:")
        print(f"  - Is filler only: {is_filler}")
        print(f"  - Contains interruption word: {has_interruption}")
        print("-" * 60)


if __name__ == "__main__":
    main()
