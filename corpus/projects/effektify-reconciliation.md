---
type: project
title: Deal reconciliation agents
url: /?project=effektify-reconciliation
date: 2026-11-08
---

# Deal reconciliation agents

## Summary
At Effektify, I built three scheduled AI agents and a Python Slack bot that keep the sales team's Slack deal posts and HubSpot in sync: they extract signed deals from Swedish Slack messages, reconcile them with HubSpot, and remind reps about missing or wrong deals. The system is in daily use by the sales team.

## Problem
Effektify's sales team celebrates every closed deal in a Slack channel, informally and in Swedish ("avtal påskrivet", "5 000 kr/mån × 3 mån"), but often never logged it in HubSpot, the CRM. So HubSpot, and every revenue figure built on it, was missing deals.

## My role
At Effektify I built the deal reconciliation system end to end: three scheduled AI agents that extract signed deals from the sales team's Swedish Slack posts, reconcile them with HubSpot, and remind reps about missing or wrong deals, plus Annoying Steve, the Python Slack bot that is the only part holding the Slack and HubSpot tokens. I built it during my Growth & AI internship in Stockholm, August to October 2026.

## Approach & tech
### The three agents
The deal reconciliation system has three scheduled AI agents. Every day, the first agent reads the new Slack posts, decides which are really signed deals (not "signing on Friday"), and turns them into structured records with MRR, term, contract value and ARR; when something is ambiguous it asks the person who posted a specific question and settles it from their reply. Every evening, a second agent compares those deals with a HubSpot export, matching company names despite legal suffixes and allowing 5% on amounts, and keeps a reconciliation list. Every morning, a third re-checks against a fresh export and has the bot message each rep whose deals are still missing or wrong, cheeky but friendly.

### Annoying Steve, the Slack bot
The bot, Annoying Steve, written in Python, is the only part of the deal reconciliation system that holds the Slack and HubSpot tokens: the agents send it commands through a private relay channel, and it obeys only approved senders and channels. Nothing ever writes to HubSpot automatically.

Tech: Python, Claude AI agents, HubSpot API, Slack API.

## Results
The deal reconciliation system is in daily use by Effektify's sales team. Every run is logged, and managers can close exceptions, like a discount agreed after posting, from a tracker page.
