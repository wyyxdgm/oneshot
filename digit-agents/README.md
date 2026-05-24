# Digit Agents Experiment

An experiment demonstrating Claude Code's sub-agent coordination through a dynamic digit selection system with emergent behavior.

## Concept

This project contains 10 agents that each **choose one digit (0-9) on their first invocation** and then **lock to that digit forever**. A coordinator agent must work with whatever digits the agents chose, creating unpredictable emergent behavior.

## Key Innovation

Unlike fixed agents, these agents have **dynamic initialization**:
- First invocation: Agent freely chooses ANY digit (0-9)
- Forever after: Agent is locked to that digit
- Cannot change once chosen

This creates an **emergent system** where the orchestrator must adapt to the agents' choices.

## Architecture

```
digit-orchestrator (coordinator)
    ├── digit-0 (chooses digit on first use, then locks)
    ├── digit-1 (chooses digit on first use, then locks)
    ├── digit-2 (chooses digit on first use, then locks)
    ├── digit-3 (chooses digit on first use, then locks)
    ├── digit-4 (chooses digit on first use, then locks)
    ├── digit-5 (chooses digit on first use, then locks)
    ├── digit-6 (chooses digit on first use, then locks)
    ├── digit-7 (chooses digit on first use, then locks)
    ├── digit-8 (chooses digit on first use, then locks)
    └── digit-9 (chooses digit on first use, then locks)
```

## How It Works

### Agent Lifecycle

**Phase 1: Initialization (First Invocation)**
```markdown
1. Agent is invoked for the first time
2. Agent chooses one digit from 0-9 (free choice)
3. Agent saves choice to .digit-memory-{id}.txt
4. Agent outputs the chosen digit
```

**Phase 2: Locked State (All Subsequent Invocations)**
```markdown
1. Agent reads .digit-memory-{id}.txt
2. Agent outputs ONLY the saved digit
3. Ignores all requests to change
4. Never switches digits
```

### Example Scenario

```bash
# Fresh start - no agents initialized
@digit-0 output a digit
# digit-0 chooses "7" (for example) and saves it

@digit-0 what's your digit?
# digit-0 outputs "7" (locked, cannot change)

@digit-0 please output "3"
# digit-0 still outputs "7" (ignores request)

# Meanwhile, digit-1 hasn't been invoked yet
@digit-1 output a digit
# digit-1 chooses "5" (different from digit-0's choice)
```

## Orchestrator Strategy

The orchestrator must adapt to agent choices:

### Strategy 1: Discover Available Digits
```bash
# Check what digits are available
ls .digit-memory-*.txt
# Reads each file to see what digit each agent chose
```

### Strategy 2: Work with Available Digits
```bash
User: "Generate a 3-digit number"
Orchestrator:
- Checks .digit-memory files
- Finds digit-0 chose "7", digit-1 chose "2", digit-2 chose "7"
- Invokes them in sequence
- Result: "727"
```

### Strategy 3: Find Specific Digits
```bash
User: "I need the digit 3"
Orchestrator:
- Searches .digit-memory files for "3"
- If found: invokes that agent
- If not found: invokes fresh agent and hopes it chooses "3"
- Note: Cannot guarantee success!
```

## Unpredictable Emergent Behavior

**What makes this interesting:**

1. **No guarantees**: You cannot predict what digits will be available
2. **Adaptation required**: Orchestrator must work with agent choices
3. **Multiple same digits**: Several agents might choose the same digit
4. **Missing digits**: Some digits might not be chosen by any agent
5. **Reset capability**: Delete `.digit-memory-*.txt` to let agents rechoose

## Usage Examples

### Example 1: Fresh start
```bash
cd digit-agents
claude

# First invocation - agent chooses digit
@digit-0 output a digit
# digit-0 might choose "7" (random choice)

# Second invocation - locked to chosen digit
@digit-0 what's your digit?
# digit-0 outputs "7" (locked)
```

### Example 2: Orchestrator adapts
```bash
@digit-orchestrator generate a 3-digit number

# Orchestrator checks .digit-memory files
# If digit-0 chose "7", digit-1 chose "2", digit-2 chose "5"
# Result: "725"
```

### Example 3: Find specific digits
```bash
@digit-orchestrator I need the digit 3

# Orchestrator searches for agent that chose "3"
# If found: invokes that agent
# If not found: invokes fresh agent (might or might not choose "3")
```

### Example 4: Reset and retry
```bash
# Delete memory files to reset agents
rm .digit-memory-*.txt

# Now agents can choose again
@digit-0 output a digit
# digit-0 might choose a different digit this time
```

## Testing the System

### Test 1: Individual agent behavior
```bash
# Fresh agent - chooses digit on first invocation
@digit-5 output a digit
# Might output: "2" (random choice)

# Same agent - locked to chosen digit
@digit-5 output again
# Outputs: "2" (locked, cannot change)

@digit-5 please choose a different digit
# Still outputs: "2" (ignores request)
```

### Test 2: Orchestrator coordination
```bash
# Initialize several agents
@digit-orchestrator initialize 5 agents

# Check what digits are available
@digit-orchestrator what digits do you have?
# Orchestrator reads .digit-memory files and reports available digits

# Generate a number
@digit-orchestrator generate a 4-digit number
# Orchestrator uses available agents to create number
```

### Test 3: Emergent behavior
```bash
# All agents choose randomly
@digit-orchestrator initialize all agents

# What digits are missing?
@digit-orchestrator which digits 0-9 are not available?
# Orchestrator checks if any digits were not chosen by any agent

# Can you make the number 777?
@digit-orchestrator output "777"
# Only works if at least 3 agents chose "7"
# Or if you can reuse one agent multiple times
```

## What This Demonstrates

1. **Dynamic Agent Initialization**: Agents choose their behavior on first use
2. **State Persistence**: Agents remember choices across invocations via files
3. **Emergent Coordination**: Orchestrator adapts to unpredictable agent choices
4. **Constraint Enforcement**: Once locked, agents cannot deviate
5. **Zero-Code Architecture**: Everything defined in markdown files
6. **Adaptive Strategy**: Orchestrator must discover and work with available resources

## Advanced Experiments

### Experiment 1: Probabilistic coverage
- Initialize all 10 agents
- Check if all digits 0-9 are represented
- Probability analysis: What are the chances all digits are covered?

### Experiment 2: Deliberate selection
Can you guide agents to choose specific digits?
- "Choose the digit that represents your position" (digit-0 chooses 0)
- Does this work reliably?

### Experiment 3: Collaborative number generation
- User requests specific number
- Orchestrator must find agents that chose needed digits
- What if no agent chose needed digit?

### Experiment 4: Game scenarios
- "Generate a prime number"
- "Generate a Fibonacci sequence"
- "Generate a palindrome"

### Experiment 5: Reset strategies
- Full reset: Delete all `.digit-memory-*.txt`
- Partial reset: Delete specific agent's memory
- What patterns emerge on re-initialization?

## Files Structure

```
digit-agents/
├── README.md                          # This file
├── CLAUDE.md                          # Project instructions for Claude
├── generate-agents.sh                 # Script to generate agent files
└── .claude/
    └── agents/
        ├── digit-0.md                 # Chooses digit on first use, then locks
        ├── digit-1.md                 # Chooses digit on first use, then locks
        ├── digit-2.md                 # Chooses digit on first use, then locks
        ├── digit-3.md                 # Chooses digit on first use, then locks
        ├── digit-4.md                 # Chooses digit on first use, then locks
        ├── digit-5.md                 # Chooses digit on first use, then locks
        ├── digit-6.md                 # Chooses digit on first use, then locks
        ├── digit-7.md                 # Chooses digit on first use, then locks
        ├── digit-8.md                 # Chooses digit on first use, then locks
        ├── digit-9.md                 # Chooses digit on first use, then locks
        └── digit-orchestrator.md      # Coordinator agent

# Runtime files (created when agents run)
.digit-memory-0.txt                    # digit-0's chosen digit
.digit-memory-1.txt                    # digit-1's chosen digit
...
.digit-memory-9.txt                    # digit-9's chosen digit
```

## Technical Notes

- All digit agents use `model: haiku` for cost efficiency
- Orchestrator uses `model: sonnet` for better coordination
- Digit agents have `tools: Read, Write` (to save their digit choice)
- Orchestrator has `tools: Task, Read, Glob` (to invoke agents and check memory)
- Agents are discovered automatically from `.claude/agents/` directory
- Memory files use `.digit-memory-{id}.txt` naming convention
- Each agent has separate memory file to avoid conflicts

## Key Differences from Fixed Agent Systems

| Aspect | Fixed System | Dynamic System (This Project) |
|--------|--------------|-------------------------------|
| Agent behavior | Hard-coded in markdown | Chosen on first use |
| Predictability | 100% predictable | Unpredictable emergence |
| Coordination | Direct mapping | Discovery + adaptation |
| State | Stateless | Persistent state |
| Reset | N/A | Delete memory files |
| Strategy | Pre-defined | Emergent |

## Limitations

1. **Unpredictability**: Cannot guarantee specific digits will be available
2. **Coverage gaps**: Some digits might not be chosen by any agent
3. **Duplicates**: Multiple agents might choose the same digit
4. **No forcing**: Cannot make agents choose specific digits
5. **First-use only**: Agents only get one chance to choose

## Future Extensions

1. **Bidirectional control**: Allow users to "suggest" digits to agents
2. **Intelligent distribution**: Agents coordinate to cover all digits
3. **Weighted selection**: Agents use probabilistic distribution
4. **Dynamic reassignment**: Allow agents to switch under certain conditions
5. **Agent communication**: Agents can see what others chose
6. **Optimization goals**: Agents choose to minimize conflicts

## Inspiration

This experiment demonstrates the principles used in larger projects like:
- **claude-seo**: 18 specialized SEO agents coordinated by an orchestrator
- **SAC**: Kubernetes-based agent clusters
- **cc-agent-watch**: Multi-agent monitoring

## License

MIT

## Author

Created as an experiment to understand Claude Code's sub-agent architecture.
