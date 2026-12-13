# MCP in a nutshell

The Model Context Protocol (MCP) is an open protocol that standardises how an AI application connects to tools and data. Instead of writing a custom integration for every tool and every assistant, a tool is exposed once by an **MCP server**, and any **MCP client** (an agent, an IDE, a chat app) can use it.

## What a server can expose

- **Tools**: actions the model can call (search tickets, create a file).
- **Resources**: data the model can read (documents, database rows).
- **Prompts**: reusable prompt templates.

## How it relates to tool calling

Tool calling is how a model asks for an action. MCP is how tools are described and served in a shared format, so the same tool definition works across clients. Under the hood the client still gives the model a list of tools and runs the loop described in the tool calling note.

## In n8n

n8n has an MCP Client Tool node (an agent can use tools from an external MCP server) and an MCP Server Trigger node (n8n workflows are exposed as tools to other clients).

## Security

Only connect servers you trust, give them the least privilege they need, and ask for confirmation before any action that changes data.
