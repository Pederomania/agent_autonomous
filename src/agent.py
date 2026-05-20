"""Agent Core: Plan-And-Act loop with Critic."""

import os
import uuid
import json
from dataclasses import dataclass, field
from typing import Any, Callable

from .memory import Memory
from .providers import get_provider, LLMProvider
from .tools import get_tool_schemas, execute_tool


@dataclass
class Config:
    """Agent configuration."""
    max_iterations: int = 20
    max_context_tokens: int = 8000
    verbose: bool = True
    planning_mode: bool = True
    require_approval: bool = False


@dataclass
class Step:
    """Single action step."""
    tool: str
    args: dict = field(default_factory=dict)
    thought: str = ""
    reasoning: str = ""


@dataclass
class Result:
    """Execution result."""
    tool: str
    output: str
    success: bool = True


class Agent:
    """
    Autonomous Agent with Plan-And-Act pattern.
    
    Flow:
    1. Planner: decompose goal into steps
    2. Executor: execute each step
    3. Critic: verify result, decide to continue/replan
    
    Similar to OpenHands/Claude Code architecture.
    """
    
    def __init__(
        self,
        provider: LLMProvider = None,
        config: Config = None,
        session_id: str = None
    ):
        self.config = config or Config()
        self.provider = provider or get_provider()
        self.session_id = session_id or str(uuid.uuid4())[:8]
        self.memory = Memory()
        self.tools = get_tool_schemas()
        self._system_prompt = self._build_system_prompt()
    
    def run(self, goal: str, context: str = "") -> str:
        """Execute goal autonomously."""
        if self.config.verbose:
            print(f"\n{'='*50}")
            print(f"[Agent] Session: {self.session_id}")
            print(f"[Agent] Goal: {goal}")
            print(f"{'='*50}\n")
        
        # Main loop
        iteration = 0
        plan = []
        history = []
        
        while iteration < self.config.max_iterations:
            iteration += 1
            
            # 1. PLANNER: get or create plan
            if not plan:
                plan = self._create_plan(goal, context, history)
                if self.config.verbose and plan:
                    print(f"[Plan] {len(plan)} steps generated")
            
            if not plan:
                msg = "[Error] Failed to create plan"
                if self.config.verbose:
                    print(msg)
                return msg
            
            # 2. EXECUTOR: execute next step
            step = plan.pop(0)
            result = self._execute_step(step)
            history.append((step.tool, result.output, result.success))
            
            if self.config.verbose:
<<<<<<< HEAD
                status = "OK" if result.success else "FAIL"
                print(f"[Step {iteration}] {step.tool} {status}")
                if result.output[:100]:
                    print(f"  -> {result.output[:100]}...")
=======
                status = "✓" if result.success else "✗"
                print(f"[Step {iteration}] {step.tool} {status}")
                if result.output[:100]:
                    print(f"  → {result.output[:100]}...")
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
            
            # 3. CRITIC: check completion
            if result.success:
                if self._is_complete(result.output, goal):
                    if self.config.verbose:
                        print(f"\n[Agent] Complete in {iteration} steps")
                    return result.output
            else:
                # Failure: replan
                plan = self._replan(goal, history)
                if self.config.verbose and plan:
                    print(f"[Replan] After failure, {len(plan)} new steps")
            
            # Checkpoint to memory
            self.memory.add_event(
                self.session_id,
                f"Step {iteration}: {step.tool} = {result.output[:80]}"
            )
        
        return f"Max iterations ({self.config.max_iterations}) reached"
    
    def _build_system_prompt(self) -> str:
        """Build system prompt with available tools."""
        tools_desc = []
        for tool in self.tools:
            params = ", ".join([f"{k}: {v}" for k, v in tool.get("params", {}).items()])
            tools_desc.append(f"- {tool['name']}({params}): {tool['description']}")
        
        return f"""You are an autonomous agent that executes goals step by step.

Available tools:
{chr(10).join(tools_desc)}

Instructions:
1. Analyze the goal and create a plan as JSON array
2. Each step: {{"tool": "name", "args": {{...}}, "thought": "why"}}
3. Execute one step at a time, observe result
4. If step fails, replan with remaining steps
5. When goal is achieved, respond with final result

Response format:
```json
[
  {{"tool": "shell", "args": {{"command": "ls"}}, "thought": "list files"}}
]
```"""
    
    def _create_plan(self, goal: str, context: str, history: list) -> list[Step]:
        """Create plan for goal."""
        # Build context from history
        hist_str = ""
        if history:
            hist_str = "\nHistory:\n" + "\n".join([
<<<<<<< HEAD
                f"- {t}: {'OK' if s else 'FAIL'} -> {o[:50]}..."
=======
                f"- {t}: {'OK' if s else 'FAIL'} → {o[:50]}..."
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
                for t, o, s in history[-5:]
            ])
        
        prompt = f"""{self._system_prompt}

Goal: {goal}
Context: {context}
{hist_str}

Generate plan:"""
        
        response = self.provider.complete(prompt)
        return self._parse_plan(response)
    
    def _parse_plan(self, response: str) -> list[Step]:
        """Parse plan from LLM response."""
        try:
            import re
            # Find JSON array
            match = re.search(r'\[.*\]', response, re.DOTALL)
            if match:
                steps = json.loads(match.group())
                return [
                    Step(
                        tool=s.get("tool", "shell"),
                        args=s.get("args", {}),
                        thought=s.get("thought", "")
                    )
                    for s in steps
                ]
        except Exception as e:
            if self.config.verbose:
                print(f"[Parse Error] {e}")
        
        # Fallback: treat as shell command
        return [Step(tool="shell", args={"command": response.strip()})]
    
    def _execute_step(self, step: Step) -> Result:
        """Execute a single step."""
        try:
            output = execute_tool(step.tool, step.args)
            return Result(tool=step.tool, output=str(output), success=True)
        except Exception as e:
            return Result(tool=step.tool, output=f"Error: {e}", success=False)
    
    def _is_complete(self, result: str, goal: str) -> bool:
        """Critic: decide if goal is complete."""
        prompt = f"""Is this result sufficient for the goal?

Goal: {goal}
Result: {result[:300]}

Respond YES or NO:"""
        response = self.provider.complete(prompt).strip().lower()
<<<<<<< HEAD
        return "yes" in response or "si" in response
=======
        return "yes" in response or "sí" in response
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
    
    def _replan(self, goal: str, history: list) -> list[Step]:
        """Replan after failure."""
        return self._create_plan(goal, "", history)


def run(goal: str, **kwargs) -> str:
    """Convenience function."""
    agent = Agent(**kwargs)
    return agent.run(goal)