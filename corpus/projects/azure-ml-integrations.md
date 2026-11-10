---
type: project
title: Claim document classification and extraction
url: /?project=azure-ml-integrations
date: 2026-11-08
---

# Claim document classification and extraction

## Summary
At Deloitte, I built the .NET orchestrator on Azure that connects Ageas Seguros's claims system to Azure Machine Learning models, which classify insurance claim documents and extract their data. It went into production as the first step in phasing out manual data entry.

## Problem
Ageas Seguros, a large insurance company in Portugal, receives all kinds of documents with every claim: invoices, doctor's notes, prescriptions and more, sometimes as PDFs and sometimes as photos. An employee looked at each one and typed its information into the system by hand. The goal of the claim document project was to remove that step: recognise what each document is, then extract its data automatically.

## My role
On the Ageas Seguros claim document project, I built the .NET orchestrator on Azure that connects Ageas's claims system to the Azure Machine Learning models: it sends each document to a classification model, then to the matching extraction model, and saves the results. I was a junior developer and did the coding; a colleague built the machine-learning models, and senior developers owned the architecture. This was as a Tech Consultant in Integration Software at Deloitte in Porto (August 2023 to August 2024).

## Approach & tech
The claim document orchestrator is written in .NET and connects Ageas's system to machine-learning models hosted in Azure. For each document it calls a classification model to find out what type of document it is, saves the answer, then sends the document to the extraction model for that type and saves the extracted data in a SQL database. It runs on Azure Functions, with Service Bus carrying the messages between steps and Blob Storage holding the documents.

Tech: C#/.NET, Azure Machine Learning, Azure Functions, Service Bus, Blob Storage, SQL.

## Results
I delivered the integration layer and the claim document system went into production at Ageas, the first step of a plan to phase out the manual typing gradually. I then moved on to another project.
