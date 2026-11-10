---
type: project
title: Mambu migration tool
url: /?project=mambu-migration
date: 2026-11-08
---

# Mambu migration tool

## Summary
At Deloitte, I built a Python tool that clones the configuration of one Mambu core-banking environment into another through the Mambu REST API. It replaced manual environment setup on a core-banking project for Western Union, was later hosted on AWS Lambda, and was later sold to other clients in financial services, including international banks.

## Problem
On a Deloitte core-banking project for Western Union built on Mambu, every new environment had to be configured by hand. Copying the configuration from one Mambu environment to another was slow, repetitive and easy to get wrong.

## My role
I built the Mambu migration tool on my own: a Python tool that clones the configuration of one Mambu core-banking environment into another through the Mambu REST API, later hosted on AWS Lambda. I was asked to automate the Mambu environment setup on a Western Union project while I was a Tech Analyst in Cloud & DevOps at Deloitte in Porto (March 2022 to August 2023).

## Approach & tech
The Mambu migration tool is a Python script that takes two Mambu environments and, through the Mambu REST API, clones the configuration of the first into the second. It was later hosted as an AWS Lambda function, so a migration ran on demand instead of by hand.

Tech: Python, Mambu REST API, AWS Lambda.

## Results
With the Mambu migration tool, setting up an environment went from long manual work to a single run. The tool outlived the Western Union project it was built for: Deloitte later sold it to other clients in the financial services sector, including other international banks.
