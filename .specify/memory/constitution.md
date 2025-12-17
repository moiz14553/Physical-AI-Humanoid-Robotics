<!-- Sync Impact Report:
Version change:  → 1.0.1
List of modified principles:
  - Introduction to Physical AI
  - Robot Sensing & Perception
  - ROS 2 Basics
  - Simulation: Gazebo & Unity
  - NVIDIA Isaac Robot Brain
  - Vision-Language-Action (VLA)
  - Final Humanoid Project
Templates requiring updates:
  - .specify/templates/plan-template.md: ⚠ pending
  - .specify/templates/spec-template.md: ⚠ pending
  - .specify/templates/tasks-template.md: ⚠ pending
  - .specify/templates/commands/*.md: ⚠ pending
Follow-up TODOs: None
-->

# Physical AI & Humanoid Robotics – AI-Native Textbook Constitution

## Core Principles

### I. Introduction to Physical AI
Covers embodied intelligence, the digital-to-physical shift, and why humanoid robots matter.

### II. Robot Sensing & Perception
Covers LiDAR, cameras, depth sensors, IMUs, and how robots sense the world.

### III. ROS 2 Basics
Covers nodes, topics, services, actions, rclpy, and basic robot control.

### IV. Simulation: Gazebo & Unity
Covers physics simulation, URDF/SDF, sensors, and Unity-based visualization.

### V. NVIDIA Isaac Robot Brain
Covers Isaac Sim, Isaac ROS, SLAM, navigation, and synthetic data generation.

### VI. Vision-Language-Action (VLA)
Covers Whisper voice commands, LLM planning, and converting text to robot actions.

### VII. Final Humanoid Project
Robot hears a command → plans → navigates → detects → manipulates an object.

---

## Book Content Requirements

Every chapter must include:
- simple explanation  
- text-described diagrams  
- code examples (ROS 2, Gazebo, Isaac, etc.)  
- a small exercise at the end  

---

## RAG Chatbot Requirements

- FastAPI backend  
- Qdrant for embeddings  
- Neon Postgres for user data  
- OpenAI Agents / ChatKit SDK  
- Supports:
  - full-book question answering  
  - selected-text-only question answering  

---

## Governance

This Constitution guides all book creation using Spec-Kit Plus and Claude Code.  
All updates require documentation and version bump.

**Version**: 1.0.1  
**Ratified**: 2025-12-11  
**Last Amended**: 2025-12-11
