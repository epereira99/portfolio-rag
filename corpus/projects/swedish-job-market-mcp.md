---
type: project
title: Swedish job market MCP server
url: /?project=swedish-job-market-mcp
date: 2026-12-03
---

# Swedish job market MCP server

## Summary
My Swedish job market MCP server is a personal project I built in my own time in November and December 2026. It lets AI assistants like Claude, ChatGPT and Cursor answer questions about the Swedish tech job market from real data: 400,000+ Data/IT job ads that Arbetsförmedlingen published on Platsbanken since January 2016, refreshed every week. It is open source and free, installed from PyPI or used through a hosted endpoint, and listed in the MCP Registry.

Tech: Python, MCP, DuckDB, Google Cloud Run, Cloud Storage, Terraform, GitHub Actions, PyPI.

## Problem
When you ask Claude or ChatGPT which skills Swedish tech employers want, it guesses or quotes old articles. Arbetsförmedlingen publishes every job ad as open data, but existing tools only search ads; none measure how skill demand changes over time. My MCP server answers questions like "How has demand for Kubernetes in Stockholm changed?" with the share of ads naming a skill, period by period. I also built it to learn MCP, data engineering at scale, cloud infrastructure as code and CI/CD.

## Approach & tech
### Data engineering pipeline
My MCP server is my main data engineering project. Its data comes from a weekly pipeline on GitHub Actions: it downloads new ads from JobTech's APIs, keeps Data/IT jobs, drops contact details, and counts reposts once (same employer, headline and month). Skills come from JobTech's own tags plus a dictionary I curated of 453 skills in 19 categories, with Swedish and English aliases, matched with regular expressions. Seniority (student, junior, mid, senior) comes from ordered regular-expression rules on the title and text, and employer industry from Statistics Sweden's company register. The result is one versioned DuckDB file of about 70 MB, with no ad text, validated before every release.

### Tools and deployment
My MCP server's main tool, skill_trends, returns the share of ads naming up to five skills or skill categories per month, quarter or year, filtered by county, occupation, employer, industry or seniority, with sample sizes and warnings for small samples. Every number is a deterministic SQL query; no LLM runs at query time. It runs on Google Cloud Run in Stockholm, scaling to zero, with every resource in Terraform and keyless CI/CD through Workload Identity Federation. Each deployment is pinned to one data version.

### Measured decisions
In my MCP server, an LLM is used only offline. DeepSeek labelled 1,012 ads to measure accuracy, and I labelled 40 ads blind to check it (95% precision). I dropped a planned LLM extraction pass over all ads after measuring that even a perfect one would add only a few points of recall, at $30–150 per run; a full pipeline run now costs nothing.

## Results
In my MCP server, the dictionary and JobTech's tags together find 92% of the skill mentions they cover, against at most 71% for the official tags alone, at similar precision (82%). The seniority rules agree with the reference in 86% of ads. On 40 test questions, four AI models, including two open-weight ones, picked the right tool in 98–100% of cases and the right arguments in 95–100%. One finding: LLM and agent skills went from 0.4% of Data/IT ads in summer 2023 to 8.4% in Stockholm and 4.3% in the rest of Sweden in summer 2026.

## What went wrong / lessons
Building my MCP server, some findings did not survive a closer look. GDPR looked like a rising skill, but in 12 of 15 ads I read it only appeared in recruitment text. The junior share of ads fell from 32% to 12%, but much of that drop is staffing agencies. My first comparison also understated JobTech's own tags, which I corrected. The lesson: check the ads behind a number before claiming it, and report targets I missed, like recall at 70.9% against a 72% target.
