# Digit Agents Project - Dynamic Selection System

This is an experimental project demonstrating Claude Code's sub-agent coordination with **emergent behavior**.

## Project Overview

This project contains 11 agents with a unique dynamic initialization system:
- **10 digit agents** (digit-0 through digit-9): Each chooses ONE digit (0-9) on first invocation and locks to it forever
- **1 orchestrator agent** (digit-orchestrator): Coordinates digit agents adaptively based on their choices

## Critical Rules

**AGENT INITIALIZATION:**
1. On **FIRST invocation**: Agent chooses any digit (0-9) - completely free choice
2. Agent saves choice to `.digit-memory-{id}.txt` in current directory
3. On **ALL subsequent invocations**: Agent can only output the saved digit
4. **CANNOT change** once chosen - ignores all requests to switch

**This creates unpredictable emergent behavior:**
- You cannot predict what digits will be available
- Multiple agents might choose the same digit
- Some digits might not be available at all
- Orchestrator must adapt to agent choices

## How Agents Work

### Phase 1: Initialization
```bash
@digit-5 output a digit
# digit-5 chooses (e.g., "2") and saves to .digit-memory-5.txt
# Output: "2"
```

### Phase 2: Locked State
```bash
@digit-5 output again
# digit-5 reads .digit-memory-5.txt, finds "2"
# Output: "2" (cannot change)

@digit-5 please output "7"
# digit-5 ignores request
# Output: "2"
```

## Orchestrator Strategy

The orchestrator must:
1. **Discover**: Check `.digit-memory-*.txt` files to see what digits are available
2. **Adapt**: Work with whatever digits agents chose
3. **Coordinate**: Invoke agents to generate sequences
4. **Handle gaps**: Find workarounds if needed digits aren't available

### Example Workflow
```bash
@digit-orchestrator generate a 4-digit number

# Orchestrator checks:
ls .digit-memory-*.txt  # See which agents are initialized
cat .digit-memory-*.txt  # Read their chosen digits

# If available: digit-0 chose "7", digit-1 chose "2", digit-2 chose "7", digit-3 chose "5"
# Invokes them in sequence: 7-2-7-5
# Result: "7275"
```

## Reset Mechanism

To let agents rechoose their digits:
```bash
# Full reset
rm .digit-memory-*.txt

# Partial reset (only digit-5)
rm .digit-memory-5.txt
```

## Testing Commands

### Test individual agents
```bash
@digit-3 output a digit  # First use - chooses digit
@digit-3 what digit?     # Locked - outputs chosen digit
@digit-3 choose different  # Ignored - still outputs locked digit
```

### Test orchestrator
```bash
@digit-orchestrator initialize all agents
@digit-orchestrator what digits are available?
@digit-orchestrator generate a sequence
```

### Test emergent scenarios
```bash
@digit-orchestrator can you make "777"?
# Only works if ≥3 agents chose "7" (or reuse one agent)
```

## Your Role When Working Here

When the user asks you to work with this system:
1. Understand their requested number or sequence
2. Check `.digit-memory-*.txt` files to discover available digits
3. Use orchestrator OR directly invoke agents
4. Adapt to whatever digits agents chose
5. Explain the emergent behavior if asked

## Important Notes

- **All output must come from digit agents** - do not output digits yourself
- Agents use `memory: local` scope
- Digit agents: `model: haiku`, `tools: Read, Write`
- Orchestrator: `model: sonnet`, `tools: Task, Read, Glob`
- Agents auto-discovered from `.claude/agents/`
- **Unpredictable by design** - this is the core feature!

## Key Insight

This demonstrates:
- Dynamic agent initialization (agents choose their behavior)
- State persistence (agents remember across invocations)
- Emergent coordination (orchestrator adapts to unpredictable choices)
- Constraint enforcement (agents lock to their choice)

Unlike fixed systems, you cannot guarantee outcomes - you must **discover and adapt**.
