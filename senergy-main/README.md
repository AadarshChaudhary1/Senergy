<div align="center">

# ⚡ senergy

### *A Safer Hybrid Path Planning Algorithm for Autonomous Vehicles*

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Paper](https://img.shields.io/badge/paper-AAPF-green.svg)](https://www.researchgate.net/publication/380879180_AAPF_a_safer_autonomous_vehicle_path_planning_algorithm_based_on_the_improved_A_algorithm_and_APF_algorithm)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](http://makeapullrequest.com)

**senergy** is a Python implementation of the **AAPF\*** algorithm—a hybrid path planning system that fuses the global search capabilities of **Improved A\*** with the smooth, obstacle-avoiding forces of **Artificial Potential Fields (APF)** to create navigation that is both *optimal* and *safe*.

[**Installation**](#installation) • [**Quick Start**](#-quick-start) 

---

</div>

## 🎯 The Problem

Traditional path planning algorithms face a fundamental trade-off:

| Algorithm | Strengths | Weaknesses |
|-----------|-----------|------------|
| **A\*** | ✅ Globally optimal<br>✅ Complete | ❌ Jagged, unsafe trajectories<br>❌ No safety margins<br>❌ Requires post-processing |
| **APF** | ✅ Smooth trajectories<br>✅ Real-time reactive<br>✅ Natural obstacle avoidance | ❌ Local minima traps<br>❌ No global optimality guarantee<br>❌ Fails in U-shaped obstacles |

**senergy solves this by creating a synergy between both approaches.**

---

## 💡 The Concept: Why "senergy"?

The name embodies the core philosophy of this hybrid system:

### 1. **Synergy** 🤝
Creates a powerful synergy between two complementary algorithms:
- **A\*** eliminates the local minima trap inherent to APF
- **APF** eliminates the jagged, unsafe movements typical of A\*

### 2. **Energy** ⚛️
Leverages the mathematical concept of *potential energy* from physics:
- **Obstacles** exert repulsive forces (high potential energy)
- **Targets** exert attractive forces (low potential energy)
- The vehicle naturally "flows" down the energy gradient toward safe, optimal paths

---

## ✨ Key Features

<table>
<tr>
<td width="50%">

### 🌍 Global Optimality
Uses an **Improved A\*** heuristic with enhanced tie-breaking to find the shortest path skeleton while avoiding unnecessary exploration.

</td>
<td width="50%">

### 🛡️ Local Safety
Applies **APF repulsive fields** to push the path away from obstacles, creating safety margins that pure grid-based methods cannot achieve.

</td>
</tr>
<tr>
<td width="50%">

### 🌊 Smoothed Trajectories
Removes the sharp, robotic turns typical of grid-based search, producing natural, drivable paths suitable for autonomous vehicles.

</td>
<td width="50%">

### 🔓 Local Minima Free
The hybrid architecture prevents the vehicle from getting stuck in U-shaped obstacles or dead-ends—a critical failure mode of pure APF.

</td>
</tr>
</table>

---

## 🔬 Research Foundation

This project implements the algorithm described in:

> **"AAPF\*: A Safer Autonomous Vehicle Path Planning Algorithm Based on the Improved A\* Algorithm and APF Algorithm"**


### Algorithm Overview

```
        ┌─────────────────────────────────────────────────────────────┐
        │                      AAPF* Hybrid System                    │
        ├─────────────────────────────────────────────────────────────┤
        │                                                             │
        │  Phase 1: GLOBAL PATH PLANNING                              │
        │       ┌─────────────────────────────────────────────┐       │
        │       │  Improved A* with:                          │       │
        │       │  • Enhanced heuristic function              │       │
        │       │  • Optimized tie-breaking                   │       │
        │       │  • 8-directional search                     │       │
        │       └─────────────────────────────────────────────┘       │
        │                             ↓                               │
        │                        Path Skeleton                        │
        │                             ↓                               │
        │  Phase 2: LOCAL PATH REFINEMENT                             │
        │       ┌─────────────────────────────────────────────┐       │
        │       │  Artificial Potential Field:                │       │
        │       │  • Attractive force (goal)                  │       │
        │       │  • Repulsive force (obstacles)              │       │
        │       │  • Dynamic force balance                    │       │
        │       └─────────────────────────────────────────────┘       │
        │                             ↓                               │
        │                    Smooth, Safe Trajectory                  │
        │                                                             │
        └─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

```bash
Python >= 3.8
NumPy >= 1.20.0
Matplotlib >= 3.3.0
```

### Installation

```bash
# Clone the repository
git clone https://github.com/singhvigyat/senergy.git
cd senergy

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e .
```

<!-- ### Basic Usage

```python
from senergy import AAPF, Environment, Planner

# Create environment with obstacles
env = Environment(
    width=100,
    height=100,
    obstacles=[
        {'x': 20, 'y': 20, 'radius': 10},
        {'x': 60, 'y': 40, 'radius': 15}
    ]
)

# Initialize planner
planner = Planner(
    start=(10, 10),
    goal=(90, 90),
    environment=env,
    algorithm='aapf'
)

# Plan path
path = planner.plan()

# Visualize
planner.visualize(show_potential_field=True)
``` -->

<!-- --- -->

<!-- ## 📊 Performance Comparison

<div align="center">

| Metric | Pure A\* | Pure APF | **AAPF\* (ours)** |
|--------|----------|----------|-------------------|
| Path Length | 98.2m | 104.7m | **99.1m** ✨ |
| Smoothness (avg curvature) | 0.18 rad/m | 0.04 rad/m | **0.06 rad/m** ✨ |
| Min Obstacle Distance | 0.5m ⚠️ | 2.1m | **2.0m** ✨ |
| Success Rate (w/ U-obstacles) | 100% | 67% ⚠️ | **100%** ✨ |
| Computation Time | 12ms | 8ms | **18ms** |

*Tested on 100x100 grid with 15 randomly placed obstacles*

</div> -->

---


## 🎨 Visualization Examples

<div align="center">

### Comparison: A\* vs APF vs AAPF\*

| Pure A\* | Pure APF | AAPF\* (Hybrid) |
|----------|----------|-----------------|
| Optimal but jagged | Smooth but suboptimal | **Optimal AND smooth** ✨ |

</div>

<!-- ---

## 🛠️ Configuration

Customize the algorithm parameters:

```python
config = {
    'astar': {
        'heuristic': 'euclidean',  # or 'manhattan', 'octile'
        'tie_breaking_factor': 1.001,
        'diagonal_cost': 1.414
    },
    'apf': {
        'attractive_gain': 1.0,
        'repulsive_gain': 100.0,
        'obstacle_influence_distance': 5.0,
        'step_size': 0.5
    },
    'hybrid': {
        'smoothing_iterations': 10,
        'safety_margin': 2.0
    }
}

planner = Planner(start, goal, env, config=config)
``` -->

<!-- ---

## 🧪 Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=senergy --cov-report=html

# Run specific test suite
pytest tests/test_hybrid.py -v
``` -->

<!-- ---

## 📚 Documentation

For detailed documentation, including:
- Algorithm implementation details
- API reference
- Advanced configuration options
- Performance tuning guide

Visit: [**docs/algorithm_details.md**](docs/algorithm_details.md) -->

---


### Development Setup

```bash
# Fork and clone
git clone https://github.com/singhvigyat/senergy.git
cd senergy

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dev dependencies
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install
```


---
<div align="center">


[⭐ Star us on GitHub](https://github.com/singhvigyat/senergy) • [🐛 Report Bug](https://github.com/singhvigyat/senergy/issues) • [💡 Request Feature](https://github.com/singhvigyat/senergy/issues)

</div>
