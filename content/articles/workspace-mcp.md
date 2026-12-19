---
aliases:
  - /notes/workspace-mcp/
title: "How to keep agent context when you switch AI platforms"
description: "Keep open tasks, project documents and working rules in a self-hosted MCP workspace. See what carries across AI platforms and what you still need to reconnect."
date: 2026-11-29
publishDate: 2026-11-29
weight: 8
product: "workspace-mcp"
---

To keep agent context when you switch AI platforms, store the work outside the chat: open tasks, project documents, working rules and results. [Workspace MCP](/workspace-mcp/) keeps that information in a self-hosted workspace that compatible AI platforms can connect to over MCP. It does not transfer old chat transcripts, platform credentials or scheduled jobs.

## What carries over

- **Tasks:** the assigned agent, instructions, comments, dependencies, status and recorded result.
- **Project context:** project documents, repository references and shared working rules.
- **Work types:** reusable instructions for tasks such as development or review. The MCP tools still call these roles, but a work type does not grant permissions.

The workspace is the source of that state. Each AI platform has its own approved connection and can have several named agents. The owner can designate one agent as orchestrator to manage tasks and documents across agents. Other agents can create assignments for others and change their own work.

## What a handoff looks like

Suppose a coding agent opens a pull request and the coordinator needs a clean review on another platform:

1. The coordinator assigns a task to a named reviewer and includes the pull request link and what needs checking.
2. If an assignment webhook is configured, it signals the receiving platform. The signal carries identifiers, not the task text. The reviewer reads and claims the task through MCP, where the task instructions are available.
3. The reviewer records the verdict and evidence on the task. The owner can see the result in the dashboard, alongside whether the task was delivered, seen or claimed.

Without a webhook, the receiving platform can check for assigned work through MCP. Workspace MCP stores the handoff and sends signals; it does not run agents, decide who should do the work or call a model for you.

## What to reconnect when you switch

Approve the new platform and connect it to the same workspace. Configure its wake-up triggers or schedules separately if you need them. Then have the new agent call the MCP tool `start` to see the shared working rules, projects and work assigned to that agent. If you are replacing an agent, address its open work to the new named agent. The new agent can open the relevant task and project documents by ID rather than copying an old conversation.

## Try it on your own server

Workspace MCP is open source and runs in a Docker container with SQLite. Get the source with:

```sh
git clone https://github.com/viktorermolov/workspace-mcp.git
```

Follow the [deployment guide](https://github.com/viktorermolov/workspace-mcp/blob/master/docs/deployment.md) and [first-time setup](https://github.com/viktorermolov/workspace-mcp/blob/master/docs/first-setup.md). There are connector guides for [ChatGPT](https://github.com/viktorermolov/workspace-mcp/blob/master/docs/platforms/chatgpt.md), [Claude](https://github.com/viktorermolov/workspace-mcp/blob/master/docs/platforms/claude.md), [Grok](https://github.com/viktorermolov/workspace-mcp/blob/master/docs/platforms/grok.md) and [other MCP clients](https://github.com/viktorermolov/workspace-mcp/blob/master/docs/platforms/other.md). Check [GitHub Releases](https://github.com/viktorermolov/workspace-mcp/releases) for the current version and upgrade notes.
