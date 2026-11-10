---
type: education
title: MSc AI Engineering, Jönköping University
url: /?project=msc-ai-engineering
date: 2026-11-08
---

# MSc AI Engineering, Jönköping University

## Overview
- **University:** Jönköping University, School of Engineering, Jönköping, Sweden
- **Degree:** Master of Science (120 credits), major in Computer Science, specialisation in Artificial Intelligence (AI) Engineering
- **Dates:** August 2024 to June 2026

After Deloitte, life was great, but AI piqued my curiosity, so I moved across Europe to Jönköping for the MSc in AI Engineering. Here I learned all about AI, and made lots of friends. The programme was taught in English and included an industrial placement course.

## What I studied
Courses in the Jönköping University MSc in AI Engineering: Mathematics for Intelligent Systems, Artificial Intelligence, Data Science, Knowledge Representation and the Semantic Web, Ethics of Artificial Intelligence, Machine Learning, Deep Learning, Data Science Programming, Reinforcement Learning, Research Methods for Intelligent Systems, State-of-the-Art in AI Research, and the Industrial Placement Course in Computer Science.

My favourite course in the MSc was Ethics of Artificial Intelligence.

## Thesis and key projects
My MSc degree project (30 credits) was the master thesis "AI Driven Sensor Optimization For Marksman Posture Analysis", done with Saab Training and Simulation. My industrial placement was at Jordbruksverket, the Swedish Board of Agriculture, on a U-Net land-segmentation proof of concept. During the MSc I also volunteered on player analysis for the football club Jönköpings Södra, and won two case competitions at JIBS.

## Course projects
### Clothing image classification for SLOWFASHION (2025)
In the Deep Learning course of my MSc, I co-developed a computer-vision project for SLOWFASHION, a second-hand fashion company: an image-classification pipeline that identifies the clothing category in product photos: dress, high heels, handbag, skirt, outerwear or boot. We trained on about 46,000 images combined from the DeepFashion dataset and custom datasets, then tested on real SLOWFASHION product photos. My part included loading SLOWFASHION's product image URLs and sorting them into these categories to build the test set, and data preprocessing. The code was structured into data-loading, preprocessing, training, validation, results and a Flask app to serve the model.

### SLOWFASHION results
In the SLOWFASHION project we compared models trained from scratch with transfer learning from MobileNet and EfficientNet. MobileNet with transfer learning was clearly the best: on 209 front and back photos of SLOWFASHION products it reached 73% accuracy, and the right category was in its top 3 guesses 93% of the time. EfficientNet with transfer learning reached 27%, and the models trained from scratch 20% (MobileNet) and 11% (EfficientNet). Including other kinds of product photos (675 images), MobileNet's accuracy dropped to 48%, with 76% top-3 accuracy.

Tech: Python, TensorFlow/Keras, MobileNet, EfficientNet, CNNs, transfer learning, image preprocessing, Flask.

### Housing cost estimation for Husgruppen (2025)
In the Machine Learning course of my MSc, I worked in a four-person team on a model that estimates the cost of building a house for Husgruppen, a partner company, from inputs such as wall area, number of windows and doors, and snow zone, to support faster budget generation. The dataset was small: 22 past house builds. My part was the feature exploration, including correlation analysis, and feature selection with Lasso regression, evaluated with cross-validation against a baseline. The final model was a linear regression on five selected features (wall area, number of tall windows, sliding doors, doors and snow zone), trained with noise-based data augmentation to make up for the small dataset.

Tech: Python, scikit-learn, pandas, NumPy, Lasso, linear regression, cross-validation, data augmentation.

## Highlights
- 1st place, JIBS Entrepreneurship Challenge (2025)
- 1st place, 24h Case Competition, JIBS Case Consulting Club (2025)
