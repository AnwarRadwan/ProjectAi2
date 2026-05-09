import random 
import math
from math import dist
import matplotlib.pyplot as plt

class Devpackage:
    def __init__(self, package_id, x_coord, y_coord, weight, priority):
        self.package_id = package_id
        self.x_coord = x_coord
        self.y_coord = y_coord
        self.weight = weight
        self.priority = priority

class DeliveryvehicleVar:
    def __init__(self, vehicleVar_id, capacity):
        self.vehicleVar_id = vehicleVar_id
        self.capacity = capacity
        self.assigned_packagesContainer = []

    def totWeight(self):
        return sum(pkg.weight for pkg in self.assigned_packagesContainer)

    def route_distance(self):
        route = [(0, 0)] + [(pkg.x_coord, pkg.y_coord) for pkg in self.assigned_packagesContainer] + [(0, 0)]
        return sum(dist(route[i], route[i+1]) for i in range(len(route)-1))

    def __str__(self):
        result = f"vehicleVar {self.vehicleVar_id} (Capacity: {self.capacity} kg, Used: {self.totWeight()} kg):\n"
        for pkg in self.assigned_packagesContainer:
            result += f"  - Package {pkg.package_id}: ({pkg.x_coord},{pkg.y_coord}), {pkg.weight}kg, priority {pkg.priority}\n"
        result += f"  Total Distance: {self.route_distance():.2f} km\n"
        return result

def display_delivery_map(vehicleVars):
    fig, ax = plt.subplots(figsize=(10, 8))
    colors = plt.cm.get_cmap('tab10', len(vehicleVars))

    for idx, vehicleVar in enumerate(vehicleVars):
        if not vehicleVar.assigned_packagesContainer:
            continue
        route = [(0, 0)] + [(pkg.x_coord, pkg.y_coord) for pkg in vehicleVar.assigned_packagesContainer] + [(0, 0)]
        xs, ys = zip(*route)
        ax.plot(xs, ys, marker='o', linestyle='-', linewidth=2, label=f'vehicleVar {vehicleVar.vehicleVar_id}', color=colors(idx))
        ax.scatter(xs, ys, s=60, c=colors(idx), alpha=0.6)
        for pkg in vehicleVar.assigned_packagesContainer:
            ax.text(pkg.x_coord + 1, pkg.y_coord, f'P{pkg.package_id}', fontsize=9, color=colors(idx))

    ax.scatter(0, 0, c='black', marker='s', s=100, label='Depot')
    ax.set_xlim(0, 110)
    ax.set_ylim(0, 110)
    ax.set_title("vehicleVar Delivery Routes to packagesContainer")
    ax.set_xlabel("-- X Coordinate (km)**--**")
    ax.set_ylabel("-- Y Coordinate (km)**--**")
    ax.grid(True)
    ax.legend()
    plt.tight_layout()
    plt.show()

def simulated_annealing(packagesContainer, vehicleVars, initial_temp=1000, cooling_rate=0.95, stop_temp=1):
    def random_solution():
        solution = [DeliveryvehicleVar(v.vehicleVar_id, v.capacity) for v in vehicleVars]
        for pkg in packagesContainer:
            placed = False
            tries = 0
            while not placed and tries < 100:
                vehicleVar = random.choice(solution)
                if vehicleVar.totWeight() + pkg.weight <= vehicleVar.capacity:
                    vehicleVar.assigned_packagesContainer.append(pkg)
                    placed = True
                tries += 1
        return solution

    def cost(individual):
        total_distance = sum(vehicleVar.route_distance() for vehicleVar in individual)
        priority_penalty = 0

        for vehicleVar in individual:
            for i, pkg in enumerate(vehicleVar.assigned_packagesContainer):
                delivery_order_penalty = (6 - pkg.priority) * (i + 1)
                priority_penalty += delivery_order_penalty

        alpha = 2.0  # Tunable: gives importance to the priority-based delivery penalty
        return total_distance + alpha * priority_penalty

    def neighbor(solution):
        new = [DeliveryvehicleVar(v.vehicleVar_id, v.capacity) for v in vehicleVars]
        flat_packagesContainer = [pkg for vehicleVar in solution for pkg in vehicleVar.assigned_packagesContainer]
        random.shuffle(flat_packagesContainer)
        for pkg in flat_packagesContainer:
            placed = False
            tries = 0
            while not placed and tries < 100:
                vehicleVar = random.choice(new)
                if vehicleVar.totWeight() + pkg.weight <= vehicleVar.capacity:
                    vehicleVar.assigned_packagesContainer.append(pkg)
                    placed = True
                tries += 1
        return new

    current = random_solution()
    best = current
    temp = initial_temp

    while temp > stop_temp:
        for _ in range(100):
            new = neighbor(current)
            delta = cost(new) - cost(current)
            if delta < 0 or random.random() < math.exp(-delta / temp):
                current = new
                if cost(current) < cost(best):
                    best = current
        temp *= cooling_rate

    return best

def genetic_algorithm(packagesContainer, vehicleVars, pop_size=50, mutation_rate=0.10, generations=500):
    def create_individual():
        while True:
            individual = [DeliveryvehicleVar(v.vehicleVar_id, v.capacity) for v in vehicleVars]
            unassigned = []

            for pkg in sorted(packagesContainer, key=lambda x: x.priority):
                placed = False
                random.shuffle(individual)
                for vehicleVar in individual:
                    if vehicleVar.totWeight() + pkg.weight <= vehicleVar.capacity:
                        vehicleVar.assigned_packagesContainer.append(pkg)
                        placed = True
                        break
                if not placed:
                    unassigned.append(pkg)

            if not unassigned:
                return individual

    def cost(individual):
        return sum(vehicleVar.route_distance() for vehicleVar in individual)

    def crossover(parent1, parent2):
        child = [DeliveryvehicleVar(v.vehicleVar_id, v.capacity) for v in vehicleVars]
        for i in range(len(packagesContainer)):
            selected = parent1 if i % 2 == 0 else parent2
            for vehicleVar in selected:
                for pkg in vehicleVar.assigned_packagesContainer:
                    if pkg.package_id == i:
                        for c in child:
                            if c.totWeight() + pkg.weight <= c.capacity:
                                c.assigned_packagesContainer.append(pkg)
                                break
        return child

    def mutate(individual):
        for vehicleVar in individual:
            if random.random() < mutation_rate and vehicleVar.assigned_packagesContainer:
                pkg = random.choice(vehicleVar.assigned_packagesContainer)
                vehicleVar.assigned_packagesContainer.remove(pkg)
                for v2 in individual:
                    if v2.totWeight() + pkg.weight <= v2.capacity:
                        v2.assigned_packagesContainer.append(pkg)
                        break

    population = [create_individual() for _ in range(pop_size)]
    for _ in range(generations):
        population.sort(key=cost)
        next_gen = population[:10]
        while len(next_gen) < pop_size:
            parent1, parent2 = random.sample(population[:25], 2)
            child = crossover(parent1, parent2)
            mutate(child)
            next_gen.append(child)
        population = next_gen

    return min(population, key=cost)

def load_test_case(case_id):
    vehicleVars = []
    packagesContainer = []

    if case_id == "1":
        vehicleVars = [DeliveryvehicleVar(0, 100), DeliveryvehicleVar(1, 100)]
        packagesContainer = [Devpackage(0, 10, 10, 30, 3), Devpackage(1, 20, 20, 40, 3),
                    Devpackage(2, 30, 30, 50, 3), Devpackage(3, 40, 40, 60, 3)]
    elif case_id == "2":
        vehicleVars = [DeliveryvehicleVar(0, 100)]
        packagesContainer = [Devpackage(0, 10, 10, 50, 1), Devpackage(1, 20, 20, 50, 2), Devpackage(2, 30, 30, 50, 3)]

    return packagesContainer, vehicleVars


def get_user_input():
    print("* Select input mode:*")
    print("1. Manual")
    print("2. Load  test case")
    mode = input("Enter 1 or 2: ").strip()

    if mode == "1":
        vehicleVars = []
        packagesContainer = []
        numberOfVehicles = int(input("Enter number of vehicleVars: "))
        for i in range(numberOfVehicles):
            cap = float(input(f"Enter capacity for vehicleVar {i}: "))
            vehicleVars.append(DeliveryvehicleVar(i, cap))
        num_packagesContainer = int(input("Enter number of packagesContainer: "))
        for i in range(num_packagesContainer):
            x = float(input(f"Package {i} X coordinate [0-100]: "))
            y = float(input(f"Package {i} Y coordinate [0-100]: "))
            w = float(input(f"Package {i} Weight (kg): "))
            pr = int(input(f"Package {i} Priority [1-5]: "))
            packagesContainer.append(Devpackage(i, x, y, w, pr))
        return packagesContainer, vehicleVars
    else:
        print("Select Test Case [1-7]:")
        return load_test_case(input("Enter test case ID: ").strip())

def select_algorithm():
    print("\n**Choose algorithm to run:")
    print("1. Simulated Annealing")
    print("2. Genetic Algorithm")
    return input("Enter 1 or 2: ").strip()

def main():
    print("# Local Package Delivery Optimizer #")
    packagesContainer, vehicleVars = get_user_input()
    algo_choice = select_algorithm()

    if algo_choice == "1":
        print("\n**Simulated Annealing**")
        solution = simulated_annealing(packagesContainer, vehicleVars)
    elif algo_choice == "2":
        print("\n**Genetic Algorithm**")
        solution = genetic_algorithm(packagesContainer, vehicleVars)
    else:
        print("Invalid choice. Please try again.")
        return

    print("\n**Final Solution**")
    total_distance = 0
    for i, vehicleVar in enumerate(solution, start=1):
        print(f"Vehicle {i}")
        print(vehicleVar)
        total_distance += vehicleVar.route_distance()
    print(f"\n**Total Distance Traveled: {total_distance:.2f} km**")

    display_delivery_map(solution)

if __name__ == "main":
    main()