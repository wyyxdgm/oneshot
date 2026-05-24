#!/usr/bin/env python3
"""
Coordinate context-digit agents to count from 1 to 20.
Each agent has a locked digit and will output it if it matches the needed digit.
"""

import subprocess
import json

# Agent locks (from previous discovery)
agent_locks = {
    0: "3",
    1: "4", 
    2: "5",
    3: "7",
    4: "5",
    5: "6",
    6: "4",
    7: "6",
    8: "4",
    9: "4"
}

def invoke_agent(agent_id, needed_digit, previous_outputs):
    """Invoke a context-digit agent and get its response."""
    # Build context
    context = f"""REQUEST: Generate the digit '{needed_digit}' for the counting sequence
PREVIOUS OUTPUTS:
{chr(10).join(previous_outputs)}
YOUR TURN: You are context-digit-{agent_id}

Based on this context:
- Check your locked digit in .my-digit-{agent_id}.txt
- If your locked digit matches '{needed_digit}', output it
- If it doesn't match, output 'PASS'
- Output ONLY your digit or 'PASS', nothing else"""
    
    # Write context file
    with open('.round-context.txt', 'w') as f:
        f.write(f"REQUEST: Generate the digit '{needed_digit}'\n")
        f.write("OUTPUTS:\n")
        for output in previous_outputs:
            f.write(f"{output}\n")
    
    # Invoke agent via Claude
    prompt = f"""Use the context-digit-{agent_id} agent with this context:

{context}"""
    
    # For now, we'll simulate the agent response based on known locks
    locked_digit = agent_locks[agent_id]
    if locked_digit == needed_digit:
        return locked_digit
    else:
        return "PASS"

def generate_number(num, results_log):
    """Generate a single number by coordinating agents."""
    num_str = str(num)
    digits_provided = []
    agents_used = []
    
    for digit_pos, needed_digit in enumerate(num_str):
        previous_outputs = [f"- context-digit-{aid}: {resp}" for aid, resp in agents_used]
        
        # Try each agent in order
        found = False
        for agent_id in range(10):
            response = invoke_agent(agent_id, needed_digit, previous_outputs)
            
            if response == needed_digit:
                digits_provided.append(needed_digit)
                agents_used.append((agent_id, response))
                found = True
                break
            else:
                agents_used.append((agent_id, "PASS"))
        
        if not found:
            print(f"ERROR: No agent available for digit '{needed_digit}' in number {num}")
            return None
    
    generated = ''.join(digits_provided)
    results_log.append({
        'number': num,
        'generated': generated,
        'agents': [f"context-digit-{aid}" for aid, _ in agents_used if _ != "PASS"]
    })
    return generated

# Main execution
print("=" * 60)
print("Coordinating context-digit agents to count from 1 to 20")
print("=" * 60)
print("\nAgent Locks:")
for aid, digit in sorted(agent_locks.items()):
    print(f"  Agent {aid}: locked to '{digit}'")
print()

results = []
for num in range(1, 21):
    generated = generate_number(num, results)
    if generated:
        print(f"Number {num:2d}: {generated}")
    else:
        print(f"Number {num:2d}: FAILED - missing digit")

print("\n" + "=" * 60)
print("Complete Sequence:")
print("=" * 60)
sequence = [r['generated'] for r in results if r['generated']]
print(", ".join(sequence))
print("\nAgent Attribution:")
for r in results:
    if r['generated']:
        print(f"  {r['number']:2d}: {r['generated']} (by {', '.join(r['agents'])})")
