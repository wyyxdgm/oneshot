#!/usr/bin/env python3
"""
Demonstrate agent coordination with agent reuse for counting 1-20.
Agents can be invoked multiple times for the same number if they have the needed digit.
"""

import subprocess
import json
import os

def invoke_context_digit_agent(agent_id, request, previous_outputs):
    """Invoke a context-digit agent (simulated for demo)."""
    
    digit_file = f".my-digit-{agent_id}.txt"
    
    if os.path.exists(digit_file):
        # Agent is locked
        with open(digit_file, 'r') as f:
            locked_digit = f.read().strip()
        
        # Check if digit matches request
        if "digit '" in request:
            needed = request.split("digit '")[1].split("'")[0]
            if locked_digit == needed:
                return locked_digit
            else:
                return "PASS"
        else:
            return "PASS"
    else:
        # Agent not locked - can choose
        if "digit '" in request:
            needed = request.split("digit '")[1].split("'")[0]
            with open(digit_file, 'w') as f:
                f.write(needed)
            return needed
        else:
            return "PASS"

def generate_sequence():
    """Generate the complete sequence 1-20 by coordinating agents."""
    
    print("=" * 70)
    print("COORDINATING CONTEXT-DIGIT AGENTS TO COUNT FROM 1 TO 20")
    print("(Agents can be reused within the same number)")
    print("=" * 70)
    print()
    
    results = []
    
    for num in range(1, 21):
        num_str = str(num)
        generated_digits = []
        agent_assignments = []
        
        print(f"\nGenerating number {num}:")
        print("-" * 50)
        
        # For each digit position in the number
        for digit_pos, needed_digit in enumerate(num_str):
            # Build context with previous outputs
            previous_outputs = []
            for aid, resp in agent_assignments:
                previous_outputs.append(f"- context-digit-{aid}: {resp}")
            
            # Create the request
            request = f"Generate the digit '{needed_digit}' for position {digit_pos + 1} of number {num}"
            
            # Try agents in order - we CAN reuse agents now!
            found = False
            for agent_id in range(10):
                # Invoke the agent
                response = invoke_context_digit_agent(
                    agent_id, 
                    request, 
                    previous_outputs
                )
                
                agent_assignments.append((agent_id, response))
                
                if response == needed_digit:
                    generated_digits.append(response)
                    print(f"  Position {digit_pos + 1} (need '{needed_digit}'): context-digit-{agent_id} → '{response}' ✓")
                    found = True
                    break
                else:
                    print(f"  Position {digit_pos + 1} (need '{needed_digit}'): context-digit-{agent_id} → PASS")
            
            if not found:
                print(f"  ERROR: No agent available for digit '{needed_digit}'")
                return None
        
        generated = ''.join(generated_digits)
        # Show which agents were used (with duplicates allowed)
        agents_used = [f"context-digit-{aid}" for aid, resp in agent_assignments if resp != "PASS"]
        results.append({
            'number': num,
            'generated': generated,
            'agents': agents_used
        })
        
        print(f"  Result: {generated} (agents: {', '.join(agents_used)})")
    
    return results

def print_summary(results):
    """Print a summary of the coordination."""
    print("\n" + "=" * 70)
    print("COORDINATION COMPLETE")
    print("=" * 70)
    print()
    
    print("Agent Lock Status:")
    for i in range(10):
        digit_file = f".my-digit-{i}.txt"
        if os.path.exists(digit_file):
            with open(digit_file, 'r') as f:
                digit = f.read().strip()
            print(f"  context-digit-{i}: locked to '{digit}'")
        else:
            print(f"  context-digit-{i}: unlocked (never used)")
    
    print()
    print("Complete Sequence (1-20):")
    sequence = [r['generated'] for r in results]
    print("  " + ", ".join(sequence))
    
    print()
    print("Detailed Attribution:")
    for r in results:
        agents_str = ", ".join(r['agents'])
        print(f"  {r['number']:2d}: {r['generated']:2s} → provided by {agents_str}")

# Main execution
if __name__ == "__main__":
    # Clear previous locks
    for i in range(10):
        digit_file = f".my-digit-{i}.txt"
        if os.path.exists(digit_file):
            os.remove(digit_file)
    
    results = generate_sequence()
    if results:
        print_summary(results)
    else:
        print("\nFailed to generate complete sequence!")
