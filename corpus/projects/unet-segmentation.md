---
type: project
title: Land analysis with U-Net segmentation
url: /?project=unet-segmentation
date: 2026-11-08
---

# Land analysis with U-Net segmentation

## Summary
During my industrial placement at Jordbruksverket, the Swedish Board of Agriculture, I worked on a computer-vision proof of concept: a U-Net model that segments "prorata" land features (trees, bushes and rocks on pasture) from orthophotos and elevation data. Final training was blocked by GPU access, so we delivered the method, infrastructure requirements and an implementation roadmap.

## Problem
Jordbruksverket pays out about SEK 13 billion a year in farm support. For pasture, the eligible area is reduced by how much of it is covered by trees, bushes and rocks, the "prorata" share. Domain experts spend long hours outlining prorata by hand on orthophotos, sometimes it can only be judged with an in-person visit, and the backlog of fields still to annotate has led to fines from the EU. The agency was keen on AI but unsure where to apply it, and our team was there to turn that interest into a proof of concept that identifies prorata automatically.

## My role
At Jordbruksverket I researched image-segmentation methods, proposed the computer-vision proof of concept, and, with one other developer, built a U-Net model that segments prorata features from orthophotos and elevation data. I also wrote the preprocessing (annotation masks, balanced 512×512 patches) and a bridge tool that opens BASEN, the agency's annotation software, at the right coordinates. This was my AI Engineering industrial placement, October to December 2025, as part of my MSc: a two-person model team alongside a two-person annotation team and a supervisor, where we narrowed three candidate ideas down to prorata segmentation.

## Approach & tech
After researching image-segmentation methods, I worked with one other developer on a U-Net model that segments prorata features from orthophotos, adding elevation data from the Lantmäteriet API for context. I wrote preprocessing that applies the annotation masks to the orthophotos. Training on whole images, over 230 million pixels each and mostly field, was far too slow and unbalanced, so I cut them into 512×512 patches with as many prorata patches as field ones.

### Annotation bridge tool
I also built a bridge tool that turns Lantmäteriet orthophoto tiles into links opening BASEN, Jordbruksverket's annotation software, at the right coordinates, so the annotation team could go straight to each location.

Tech: U-Net, computer vision, semantic segmentation, Lantmäteriet API, orthophotos, elevation data, Python.

## Results
Data access came late, and the U-Net model was too heavy for a laptop: an overnight run finished 5 of 50 epochs in 14 hours. GPU access couldn't be set up in time, despite daily work with the AI Lab, so instead of a trained model we delivered a final presentation with the method, the hardware and infrastructure it needs, and a roadmap for taking it further. What Jordbruksverket did with it afterwards is unknown.

## What went wrong / lessons
The main lesson from the Jordbruksverket project: surface infrastructure limits early, because in real projects, data and hardware access are often the critical path. Looking back, I would have pushed for GPU access much earlier.
