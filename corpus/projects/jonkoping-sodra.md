---
type: project
title: Player analysis for Jönköpings Södra
url: /?project=jonkoping-sodra
date: 2026-11-08
---

# Player analysis for Jönköpings Södra

## Summary
As a volunteer, I built the player-analysis section of an analytics hub for Jönköpings Södra, a Swedish football club: a Python pipeline that pulls Wyscout and SofaScore data and generates a scouting report for any player, published to the club's analytics dashboard.

## Problem
Jönköping University and Jönköpings Södra, a small Swedish football club, announced a partnership to build an analytics hub for the club. A small club has no data department: management and the coach needed a quick, repeatable way to see how a player really performs.

## My role
For Jönköpings Södra I built the player-analysis section of the club's analytics hub: a Python pipeline that pulls Wyscout and SofaScore data and generates a scouting report for any player. I love football, so I contacted the teacher responsible for the partnership and joined as a volunteer, owning the player-analysis section. I built it between June and August 2026.

## Approach & tech
The Jönköpings Södra player-analysis pipeline is written in Python (about 4,000 lines). It pulls match events and advanced stats from the Wyscout API and player information from SofaScore, and caches league-wide data so reports rebuild quickly. Each player is benchmarked against the league's players in the same position, bucketed by where they spent the most minutes.

### Scouting reports
From that data it generates a self-contained HTML report per player: a pizza chart against the position's benchmarks, comparison radars, a position map, a shot map sized by xG, assist, dribble and pass maps, heatmaps, and position-specific views such as wingers' dribbles against xG + xA.

Tech: Python, Wyscout API, SofaScore API, Supabase, data enrichment, caching, data visualization.

## Results
The Jönköpings Södra scouting reports are published to the club's analytics dashboard, where management and the coach can open them for any player.
