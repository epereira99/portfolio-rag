---
type: project
title: OutSystems–Salesforce integration layer
url: /?project=outsystems-salesforce
date: 2026-11-08
---

# OutSystems–Salesforce integration layer

## Summary
At Deloitte, I built most of a .NET integration layer on Azure for Ageas Seguros that serves a simplified slice of Salesforce data to an OutSystems front end, plus a nightly job that loads hundreds of thousands of records from the company's other systems into Salesforce.

## Problem
Ageas Seguros was building a front end in OutSystems on top of a Salesforce back end. The OutSystems front end needed only a small, simple slice of the Salesforce data. And much of the data Salesforce needed didn't live there: it sat in other databases and systems across the company.

## My role
I was a Tech Consultant in Integration Software at Deloitte in Porto. On the OutSystems–Salesforce integration we were two developers, overseen by a senior developer; I didn't design the architecture, but I built the majority of both the integration layer and the nightly load.

## Approach & tech
The integration layer is written in .NET on Azure. It consumes the Salesforce API, simplifies the data, and exposes its own API that sends OutSystems only what it needs. Alongside it, a nightly load brings data from the company's other systems into Salesforce: hundreds of thousands of records every night.

Tech: C#/.NET, Azure, REST APIs, Salesforce API, OutSystems.

## Results
I built the majority of the OutSystems–Salesforce integration layer and the nightly load, wrote the documentation, and handed them over to my colleagues before I left the project.
