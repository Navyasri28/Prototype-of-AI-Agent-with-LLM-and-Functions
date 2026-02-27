"""
Agent Core – the ReAct (Reason → Act → Observe) loop.

This module ties together the LLM client and the tool registry to let the
agent autonomously reason about a user query, call tools, observe results,
and iterate until it has a final answer.
"""

import json
import google.generativeai as genai
from agent.llm import call as llm_call
from tools.registry import registry

# Maximum tool-call iterations to prevent infinite loops
MAX_ITERATIONS = 10


class AgentSession:
    """Maintains conversation history and runs the agent loop."""

    def __init__(self):
        self.history: list[dict] = []
        self.tool_trace: list[dict] = []  # log of tool calls for the UI

        # Auto-discover tools
        registry.auto_discover()

    def reset(self):
        """Clear conversation history and tool trace."""
        self.history = []
        self.tool_trace = []

    def run(self, user_message: str) -> dict:
        """
        Run the full agent loop for one user turn.

        Returns
        -------
        dict with keys:
            response : str         – the agent's final text answer
            tool_calls : list[dict] – trace of every tool call made
        """
        # 1. Add the user message to history
        self.history.append({
            "role": "user",
            "parts": [genai.protos.Part(text=user_message)],
        })

        tool_calls_this_turn: list[dict] = []
        tool_declarations = registry.list_declarations()

        for iteration in range(MAX_ITERATIONS):
            # 2. Call the LLM
            response = llm_call(self.history, tool_declarations)
            candidate = response.candidates[0]
            parts = candidate.content.parts

            # 3. Check if the model wants to call a function
            function_calls = [p for p in parts if p.function_call.name]

            if not function_calls:
                # No function calls → we have the final text answer
                text = "".join(p.text for p in parts if p.text)
                self.history.append({
                    "role": "model",
                    "parts": parts,
                })
                return {
                    "response": text,
                    "tool_calls": tool_calls_this_turn,
                }

            # 4. Execute each function call
            self.history.append({
                "role": "model",
                "parts": parts,
            })

            function_response_parts = []
            for fc in function_calls:
                fn_name = fc.function_call.name
                fn_args = dict(fc.function_call.args) if fc.function_call.args else {}

                # Execute the tool
                result = registry.invoke(fn_name, fn_args)

                # Record the trace
                trace_entry = {
                    "iteration": iteration + 1,
                    "tool": fn_name,
                    "arguments": fn_args,
                    "result": result[:500],  # truncate for UI
                }
                tool_calls_this_turn.append(trace_entry)
                self.tool_trace.append(trace_entry)

                # Build the function response part
                function_response_parts.append(
                    genai.protos.Part(
                        function_response=genai.protos.FunctionResponse(
                            name=fn_name,
                            response={"result": result},
                        )
                    )
                )

            # 5. Feed the tool results back to the LLM
            self.history.append({
                "role": "user",
                "parts": function_response_parts,
            })

        # If we exhausted iterations, return what we have
        return {
            "response": "I've reached the maximum number of tool calls. Here's what I found so far based on the tools I used.",
            "tool_calls": tool_calls_this_turn,
        }
