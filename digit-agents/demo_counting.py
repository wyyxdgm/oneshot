#!/usr/bin/env python3
"""
Demonstrate proper agent coordination for counting 1-20.
This script shows how to invoke context-digit agents with proper context passing.
"""

import subprocess
import json
import os

def invoke_context_digit_agent(agent_id, request, previous_outputs):
    """
    Invoke a context-digit agent by creating the proper context and
    simulating the agent's decision process.
    
    In a real implementation, this would use the Task tool to invoke the agent.
    For this demo, we simulate the agent behavior based on the agent's rules.
    """
    
    # Check if agent already has a locked digit
    digit_file = f".my-digit-{agent_id}.txt"
    
    if os.path.exists(digit_file):
        # Agent is locked - read the digit
        with open(digit_file, 'r') as f:
            locked_digit = f.read().strip()
        
        # Agent decides if its digit fits the request
        # For counting, we check if the locked digit matches what's needed
        # Extract the needed digit from the request
        if "digit '" in request:
            needed = request.split("digit '")[1].split("'")[0]
            if locked_digit == needed:
                return locked_digit
            else:
                return "PASS"
        else:
            return "PASS"
    else:
        # Agent is not locked - it can choose a digit
        # For this demo, we'll have agents choose digits strategically
        # based on the counting sequence needs
        
        # Extract what digit is needed from the request
        if "digit '" in request:
            needed = request.split("digit '")[1].split("'")[0]
            # Agent chooses this digit and locks to it
            with open(digit_file, 'w') as f:
                f.write(needed)
            return needed
        else:
            return "PASS"

def generate_sequence():
    """Generate the complete sequence 1-20 by coordinating agents."""
    
    print("=" * 70)
    print("COORDINATING CONTEXT-DIGIT AGENTS TO COUNT FROM 1 TO 20")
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
            
            # Try agents in order until one provides the needed digit
            found = False
            for agent_id in range(10):
                # Check if this agent was already used in this number
                already_used = [aid for aid, _ in agent_assignments]
                if agent_id in already_used:
                    continue
                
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
    results = generate_sequence()
    if results:
        print_summary(results)
    else:
        print("\nFailed to generate complete sequence!")
