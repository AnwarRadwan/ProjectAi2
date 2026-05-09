# Local Package Delivery Optimizer

A Python-based optimization tool designed to solve the **Vehicle Routing Problem (VRP)** for local package delivery. The system optimizes the assignment of packages to delivery vehicles and determines the most efficient routes to minimize total distance and respect package priorities.

## 🚀 Overview
The optimizer uses heuristic and meta-heuristic algorithms to find near-optimal solutions for delivery logistics, considering:
- **Vehicle Capacities**: Ensuring no vehicle exceeds its weight limit.
- **Package Priorities**: Prioritizing urgent deliveries.
- **Distance Minimization**: Reducing the total travel distance from the depot and back.

## 🧠 Algorithms
The project implements two major optimization techniques:
1.  **Simulated Annealing (SA)**: A probabilistic technique for approximating the global optimum of a given function. It includes a penalty system for priority-based delivery order.
2.  **Genetic Algorithm (GA)**: An evolutionary approach using selection, crossover, and mutation to evolve a population of solutions toward the most efficient delivery plan.

## 🛠️ Features
- **Flexible Input**: Supports manual data entry or loading predefined test cases.
- **Constraint Handling**: Strictly enforces vehicle weight capacities.
- **Visualization**: Generates a 2D map of delivery routes using `matplotlib`.
- **Metrics**: Calculates total distance and provides detailed reports for each vehicle's assignment.

## 📂 Project Structure
- `main.py`: The core application containing algorithms, classes, and logic.
- `test_main.py`: Unit tests or testing scripts for validation.
- `input.txt` & `vehicles.txt`: Data files for input and vehicle configurations.

## 📋 Prerequisites
Ensure you have the following installed:
- Python 3.x
- `matplotlib` (for route visualization)

Install dependencies via pip:
```bash
pip install matplotlib
```

## 🏃 How to Run
1.  Navigate to the project directory:
    ```bash
    cd Project1/PythonProject4
    ```
2.  Execute the main script:
    ```bash
    python main.py
    ```
3.  Follow the on-screen prompts to choose the input mode and the desired algorithm.

## 📊 Visualization
After the optimization process completes, the tool displays a graphical map showing:
- The **Depot** (starting point at 0,0).
- Individual **Routes** for each vehicle in different colors.
- **Package locations** labeled by their IDs.
