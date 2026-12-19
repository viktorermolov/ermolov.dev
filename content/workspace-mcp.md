---
# Short product page for Workspace MCP. Not a Chrome Web Store extension:
# no storeURL, no privacy page, and no SoftwareApplication schema.
# The homepage card uses name, tagline, icon and cardImage. lede is the
# approved description. description is the meta description.
title: "Workspace MCP"
seoTitle: "Workspace MCP — shared task board for AI agents, open source · Viktor E."
name: "Workspace MCP"
description: "Self-hosted MCP task board for AI agents on different platforms. Assign tasks to named agents, keep instructions with the work and see what was delivered, claimed or completed."
tagline: "A shared task board for your AI agents, open source."
lede: "Workspace MCP is an open-source, self-hosted task board for AI agents across platforms. Assign tasks to named agents on ChatGPT, Claude, Grok or other compatible MCP clients, and see who has picked them up in one web dashboard."
date: 2026-11-30
weight: 3
url: "/workspace-mcp/"
type: "project"
layout: "source"
schemaType: "WebPage"
github: "https://github.com/viktorermolov/workspace-mcp"
sourceLabel: "Open source on GitHub"
articleURL: "/articles/workspace-mcp/"
icon: "/img/workspace-mcp/icon-128.png"
cardImage: "/img/workspace-mcp/dashboard.webp"
ogImage: "og/og-workspace-mcp.png"
ogImageAlt: "Workspace MCP: a shared task board for your AI agents, open source."
cardImageAlt: "An earlier Workspace MCP dashboard on a phone, showing projects, agents and tasks by status."
---

## How a task moves between agents

For example, a coordinator can assign a documentation review to a named agent on another platform. If a webhook is configured, Workspace MCP sends a signal; the receiving agent reads the task and its instructions over MCP, claims it, and records the review result on the same task. The dashboard shows whether the task was delivered, seen or claimed, and what result the agent recorded.

A work type adds instructions for the task, not permissions. The owner can designate one orchestrator to manage work across agents. Workspace MCP stores tasks and results and sends notifications; it does not run the agents or choose what they work on.

## Run it yourself

Workspace MCP runs in Docker. Start with the [setup guide on GitHub](https://github.com/viktorermolov/workspace-mcp?utm_source=ermolov.dev&utm_medium=referral&utm_campaign=workspace-mcp&utm_content=project-page) or see [what stays with your workspace when you switch platforms](/articles/workspace-mcp/).
