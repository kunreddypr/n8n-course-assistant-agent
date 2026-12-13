# Tool calling and agents

A language model only produces text. **Tool calling** (also called function calling) lets it ask for an action in a structured way: instead of guessing, it returns the name of a tool and a JSON object of arguments. The application runs the tool and sends the result back to the model, which then writes the final answer.

## The loop

1. The application sends the conversation plus a list of tool definitions (name, description, parameters as JSON schema).
2. The model either answers or replies with a tool call, for example `get_learner_progress({"learner_id": "l001"})`.
3. The application executes the call, appends the result to the conversation and calls the model again.
4. This repeats until the model gives a final answer or a maximum number of iterations is reached.

An **agent** is this loop plus a goal and a set of tools. The model decides which tool to use and in which order.

## Writing good tool definitions

- Use a precise name and a description that says *when* to use the tool and when not to.
- Describe each parameter and its format. The model only knows what the description tells it.
- Keep tools small and single-purpose. Return compact JSON, not whole pages.
- Return clear error messages so the model can recover or explain the problem.

## Guardrails

Cap the number of iterations, validate arguments on the server side, give tools the minimum permissions (read-only where possible) and never let the model build raw SQL or URLs from untrusted text without checks.
