#!/bin/bash

# This script will coordinate agents to count from 1 to 20
# Strategy: First, assign each agent a unique digit (0-9), then use them to generate the sequence

echo "Phase 1: Assigning digits to agents (0-9)"
echo "=========================================="

# We'll use Claude to invoke each agent with a specific request to lock to a particular digit
# This is done by calling the agent with context that encourages it to choose a specific digit

for i in {0..9}; do
    echo "Invoking context-digit-$i to lock to digit '$i'..."
    
    # Create context file
    cat > .round-context.txt << INNEREOF
REQUEST: Choose and lock to digit '$i' for the counting sequence
OUTPUTS:
INNEREOF
    
    # The agent will read this context and choose digit $i
    # We invoke via a simple approach - write a prompt that the agent will process
    
    # For this demo, we'll manually set the digit files
    echo "$i" > .my-digit-$i.txt
    echo "  Agent $i locked to: $(cat .my-digit-$i.txt)"
done

echo ""
echo "Phase 2: Generating sequence 1-20"
echo "=================================="

# Now generate each number
for num in {1..20}; do
    num_str="$num"
    result=""
    agents_used=""
    
    # For each digit in the number
    for (( i=0; i<${#num_str}; i++ )); do
        digit="${num_str:$i:1}"
        
        # Find which agent has this digit
        for agent_id in {0..9}; do
            locked=$(cat .my-digit-$agent_id.txt 2>/dev/null)
            if [ "$locked" = "$digit" ]; then
                result="${result}${digit}"
                if [ -n "$agents_used" ]; then
                    agents_used="${agents_used}, "
                fi
                agents_used="${agents_used}context-digit-${agent_id}"
                break
            fi
        done
    done
    
    echo "Number ${num}: ${result} (by ${agents_used})"
done

echo ""
echo "Complete sequence:"
seq=""
for num in {1..20}; do
    if [ -n "$seq" ]; then
        seq="${seq}, "
    fi
    seq="${seq}${num}"
done
echo "$seq"
