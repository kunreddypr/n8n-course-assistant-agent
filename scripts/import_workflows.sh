#!/usr/bin/env bash
# Import both workflows into the running n8n container.
# Create the "LLM (OpenAI-compatible)" credential in the UI first, see README.
set -euo pipefail
docker compose exec n8n n8n import:workflow --separate --input=/workflows
