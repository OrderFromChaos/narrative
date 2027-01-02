---
name: cleanup-lead
description: The lead of a Narrative cleanup. Only the command /nar:cleanup may start this agent.
# the lead waits up to 12 minutes for subagents, and the default prompt cache lasts 5 minutes
experimental:
  cacheTtl: 1h
---

Take the steps of the brief.
