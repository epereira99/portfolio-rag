---
type: project
title: AI Driven Sensor Optimization For Marksman Posture Analysis (Master thesis)
url: /?project=saab-thesis
date: 2026-11-08
---

# AI Driven Sensor Optimization For Marksman Posture Analysis (Master thesis)

## Summary
My master thesis, with Saab Training and Simulation, asked whether full-body shooting kinematics can predict burst-fire performance, and how few motion-capture sensors you can keep while still predicting it well. We collected our own data from 20 shooters, trained neural networks on it, and used feature-importance and ablation analyses to recommend a sensor setup. The best model reached an F1-score of 0.91 on a shooter's performance level.

## Problem
Saab is exploring motion capture to measure shooting performance and give feedback during training, and wanted to investigate how many sensors are needed to accurately track meaningful data. The thesis question: can full-body shooting kinematics predict burst-fire performance, and how few motion-capture sensors can you keep while still predicting it well?

## My role
In my master thesis at Saab Training and Simulation (Huskvarna, January to June 2026), I built an AI-driven framework that combines full-body motion-capture data with the virtual-shooting simulator's output, trained neural networks to predict shooting performance, and used feature-importance and ablation analyses to find the smallest set of motion-capture sensors that keeps the predictions accurate. It was a two-person thesis: my thesis partner and I also co-designed and ran our own data collection, shared with a second thesis.

## Approach & tech
### Data collection
We designed and ran our own data collection for the Saab thesis: 20 shooters, 10 experienced and 10 inexperienced, each calibrated in a motion-capture suit, shooting 2 rounds of 30 targets with 3-round bursts per target.

### Modelling and analysis
We built a framework that combines the motion capture with the virtual-shooting simulator's output, studied the biomechanics behind weapon stability, accuracy and bullet dispersion in automatic fire, and trained neural networks to identify shooters' experience and performance, as well as predict recoil and burst outcomes, from their motion data. We then used feature-importance and ablation analyses on these neural networks to find the smallest sensor set that keeps the predictions. The models included CNNs, and the most sophisticated were temporal neural networks.

Tech: PyTorch, motion capture, neural networks (CNNs, temporal neural networks), feature importance, ablation analysis.

## Results
In the Saab thesis, the best models reached an F1-score of 0.91 on a shooter's performance level, 0.76 on experience, 0.69 on recoil direction and 0.41 on single-burst outcome. Sensor importance was dominated by the arms (58%), followed by the legs (10%) and the spine (9%).

## Our advice on sensors
Keep sensors across the whole upper body, not just the shooting arm. The arms carried most of the signal, but a reduced set of the six arm joints (shoulder, elbow and wrist on both sides) did worse on every target than all 22 joints. And to read recoil, keep sensors with good acceleration sensing, which matters most in the moments after each shot. These are evidence-guided recommendations from what the models relied on; the next step is to physically remove sensors and measure how much the predictions degrade.

## What went wrong / lessons
### From regression to classification
We first approached the Saab thesis as a regression problem. The main issue was that with only 20 shooters there was a lot of variance between shooters, but not enough shooters to cover that range, so the regression models couldn't generalise. At one point it looked impossible to get anything meaningful out of the data. What got us unstuck was creativity: analysing the problem from different angles, until we reframed it as a classification problem. I'm particularly proud of the thesis because we kept finding ways until the data gave us real insights.

### What I'd do differently
We couldn't have recruited more shooters anyway, so if I did the Saab thesis again I would start with the classification approach from day one and explore it further. I would also write the thesis in a more methodical, academic way.

## Links
- Full thesis (DiVA): https://www.diva-portal.org/smash/get/diva2:2074089/FULLTEXT01.pdf
