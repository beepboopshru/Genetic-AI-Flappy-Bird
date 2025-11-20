# Flappy Bird AI

A self-learning AI that learns to play Flappy Bird using Neural Networks and Genetic Algorithms. Built from scratch in Python with Pygame.

## 🧠 AI Architecture

### Neural Network
Each bird has its own brain (Neural Network) with the following topology:
- **Inputs (4 nodes)**:
  1. Bird's Y position
  2. Bird's Vertical Velocity
  3. Horizontal distance to the next pipe
  4. Vertical position of the next pipe's gap
- **Hidden Layer**: 6 neurons
- **Output (1 node)**: If output > 0.5, the bird jumps

### Genetic Algorithm
The AI evolves over generations to improve its gameplay:
- **Population**: 100 birds per generation
- **Selection**: Top performing birds are selected as parents
- **Crossover**: Offspring inherit traits from two parents
- **Mutation**: Random adjustments to weights to introduce variety
- **Fitness**: Based on survival time (frames alive)

## 🎮 Features

- **Visualized Learning**: Watch the population evolve in real-time
- **Live Stats**: Generation count, alive birds, and best fitness displayed on screen
- **Constant Spawning**: Pipes spawn at fixed distances for consistent training
- **Fast Training**: Optimized for CPU performance

## 🚀 Getting Started

### Requirements
```bash
pip install pygame
```

### Running the Simulation
```bash
python main.py
```

## 📈 How it Works

1. **Generation 1**: Birds act randomly. Most crash immediately.
2. **Selection**: The game identifies birds that survived the longest.
3. **Evolution**: A new generation is created from the best birds of the previous generation.
4. **Improvement**: Over time (usually 5-15 generations), birds learn to navigate pipes and stay alive indefinitely.

## 🛠️ Configuration

You can tweak these variables in `main.py` to experiment:
- `POPULATION_SIZE`: Number of birds (default: 100)
- `MUTATION_RATE`: Chance of mutation (default: 0.1)
- `PIPE_SPAWN_DISTANCE`: Horizontal space between pipes (default: 220)
