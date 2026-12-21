---
name: migrate-to-long-running
description: >-
  Use when moving this repo's LangGraph agent to datarobot-long-running-agent: keep its graph
  as is, or rebuild it as a deep agent.
---

# Migrate a LangGraph agent to datarobot-long-running-agent

1. Ask the user for the path of their datarobot-long-running-agent checkout, unless they gave
   it. Don't search for one. If they have none, tell them to get one first.
2. Read
   `<datarobot-long-running-agent checkout>/.agents/skills/migrate-from-agent-application/SKILL.md`
   and follow it for this repo's agent, with this repo's path as the datarobot-agent-application
   checkout. Its "this repo" is the datarobot-long-running-agent checkout; this repo is only read.
   If that file is missing, stop and ask the user to update that checkout to its latest version.
