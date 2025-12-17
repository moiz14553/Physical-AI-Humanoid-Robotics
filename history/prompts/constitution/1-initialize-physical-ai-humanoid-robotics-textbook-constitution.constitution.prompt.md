---
id: 1
title: Initialize Physical AI & Humanoid Robotics Textbook Constitution
stage: constitution
date: 2025-12-11
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: user
command: /sp.constitution Title: Physical AI & Humanoid Robotics – AI-Native Textbook

Goal:
Create a short, chapter-wise textbook using Docusaurus, built fully with Spec-Kit Plus + Claude Code, and deploy it to GitHub Pages.
Add a RAG chatbot that answers questions from the book.

Core Deliverables
Write the full book (6–7 chapters) with Spec-Kit Plus + Claude Code.

Deploy the book on GitHub Pages.

Add a RAG chatbot using:

OpenAI Agents / ChatKit SDK

FastAPI

Qdrant Cloud

Neon Postgres
Must support:

book-wide search

selected-text-only search

Optional high-score features (bonus):

Sub-agents + skills

Better-Auth signup/signin

Content personalization button

Urdu translation button

Book Structure (6–7 Chapters)
Chapter 1 — Introduction to Physical AI
Embodied intelligence, digital-to-physical shift, why humanoid robots matter.

Chapter 2 — Robot Sensing & Perception
LiDAR, cameras, depth, IMUs, force sensors; how robots see and feel the world.

Chapter 3 — ROS 2 Basics
Nodes, topics, services, actions, rclpy, simple robot control.

Chapter 4 — Simulation: Gazebo & Unity
Physics simulation, URDF/SDF, sensors, Unity visual interaction.

Chapter 5 — NVIDIA Isaac Robot Brain
Isaac Sim, Isaac ROS, SLAM, navigation, synthetic data.

Chapter 6 — Vision-Language-Action (VLA)
Whisper voice commands, LLM planning, converting text commands to robot actions.

Chapter 7 — Final Humanoid Project
A robot hears a command → plans → navigates → detects → manipulates object.

Chapter Requirements
Every chapter must include:

simple explanation

diagrams (text described)

code examples (ROS 2, Gazebo, Isaac, etc.)

a small exercise

RAG Chatbot Requirements
FastAPI backend

Qdrant embeddings

Neon Postgres for user data

ChatKit/OpenAI Agents for response

Support:

full-book QA

selected-text QA

Optional Bonus Features
Better-Auth login

Personalized content per user

Urdu translation button

Claude sub-agents for reusable intelligence
labels: ["constitution", "initialization"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
- .specify/memory/constitution.md
tests:

---

## Prompt

```text
Title: Physical AI & Humanoid Robotics – AI-Native Textbook

Goal:
Create a short, chapter-wise textbook using Docusaurus, built fully with Spec-Kit Plus + Claude Code, and deploy it to GitHub Pages.
Add a RAG chatbot that answers questions from the book.

Core Deliverables
Write the full book (6–7 chapters) with Spec-Kit Plus + Claude Code.

Deploy the book on GitHub Pages.

Add a RAG chatbot using:

OpenAI Agents / ChatKit SDK

FastAPI

Qdrant Cloud

Neon Postgres
Must support:

book-wide search

selected-text-only search

Optional high-score features (bonus):

Sub-agents + skills

Better-Auth signup/signin

Content personalization button

Urdu translation button

Book Structure (6–7 Chapters)
Chapter 1 — Introduction to Physical AI
Embodied intelligence, digital-to-physical shift, why humanoid robots matter.

Chapter 2 — Robot Sensing & Perception
LiDAR, cameras, depth, IMUs, force sensors; how robots see and feel the world.

Chapter 3 — ROS 2 Basics
Nodes, topics, services, actions, rclpy, simple robot control.

Chapter 4 — Simulation: Gazebo & Unity
Physics simulation, URDF/SDF, sensors, Unity visual interaction.

Chapter 5 — NVIDIA Isaac Robot Brain
Isaac Sim, Isaac ROS, SLAM, navigation, synthetic data.

Chapter 6 — Vision-Language-Action (VLA)
Whisper voice commands, LLM planning, converting text commands to robot actions.

Chapter 7 — Final Humanoid Project
A robot hears a command → plans → navigates → detects → manipulates object.

Chapter Requirements
Every chapter must include:

simple explanation

diagrams (text described)

code examples (ROS 2, Gazebo, Isaac, etc.)

a small exercise

RAG Chatbot Requirements
FastAPI backend

Qdrant embeddings

Neon Postgres for user data

ChatKit/OpenAI Agents for response

Support:

full-book QA

selected-text QA

Optional Bonus Features
Better-Auth login

Personalized content per user

Urdu translation button

Claude sub-agents for reusable intelligence
```

## Response snapshot

The `constitution.md` file was updated with project details including core principles based on book chapters, content requirements, RAG chatbot requirements, and governance.

## Outcome

- ✅ Impact: Constitution updated to reflect project requirements.
- 🧪 Tests: No tests run.
- 📁 Files: .specify/memory/constitution.md modified.
- 🔁 Next prompts: Review and update other templates (plan, spec, tasks, commands) for alignment.
- 🧠 Reflection: The `create-phr.sh` script failed, requiring manual PHR creation. This process should be robust for future use.

## Evaluation notes (flywheel)

- Failure modes observed: `create-phr.sh` script could not find template.
- Graders run and results (PASS/FAIL): null
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Fix `create-phr.sh` template path or provide a more robust fallback.
