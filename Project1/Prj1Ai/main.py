import random
import math
import matplotlib.pyplot as plt
import os

# Define the package and vehicle classes
class Package:
    def __init__(self, x, y, weight, priority):
        self.x = x
        self.y = y
        self.weight = weight
        self.priority = priority


class Vehicle:
    def __init__(self, capacity):
        self.capacity = capacity
        self.packages = []


# Function to calculate Euclidean distance
def euclidean_distance(x1, y1, x2, y2):
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

# Function to initialize a random solution by assigning packages to vehicles
def initialize_solution(packages, vehicles):
    random.shuffle(packages)

    for vehicle in vehicles:
        vehicle.packages.clear()

    vehicle_index = 0
    for package in packages:
        if vehicle_index >= len(vehicles):
            print("Not enough vehicles for all packages.")
            break

        current_vehicle = vehicles[vehicle_index]
        if sum(p.weight for p in current_vehicle.packages) + package.weight <= current_vehicle.capacity:
            current_vehicle.packages.append(package)
        else:
            vehicle_index += 1
            if vehicle_index < len(vehicles):
                vehicles[vehicle_index].packages.append(package)
            else:
                print("Package skipped due to capacity limits:", vars(package))
                break

    return vehicles

# Function to calculate the total cost (distance) of the solution
def calculate_cost(vehicles):
    total_distance = 0
    for vehicle in vehicles:
        route = [(0, 0)]
        for p in vehicle.packages:
            route.append((p.x, p.y))
        route.append((0, 0))

        for i in range(len(route) - 1):
            total_distance += euclidean_distance(route[i][0], route[i][1], route[i + 1][0], route[i + 1][1])

    return total_distance

# Simulated Annealing algorithm
def simulated_annealing(packages, vehicles, initial_temp=1000, cooling_rate=0.95, stopping_temp=1, iterations_per_temp=100):
    solution = initialize_solution(packages, vehicles)
    current_temp = initial_temp
    best_solution = solution
    best_cost = calculate_cost(solution)

    while current_temp > stopping_temp:
        for _ in range(iterations_per_temp):
            new_solution = perturb_solution(solution)
            new_cost = calculate_cost(new_solution)
            if accept_solution(best_cost, new_cost, current_temp):
                solution = new_solution
                if new_cost < best_cost:
                    best_solution = new_solution
                    best_cost = new_cost
        current_temp *= cooling_rate
    return best_solution

# Function to perturb the solution (modify the current solution)
def perturb_solution(solution):
    vehicle1, vehicle2 = random.sample(solution, 2)
    if vehicle1.packages and vehicle2.packages:
        package1 = random.choice(vehicle1.packages)
        package2 = random.choice(vehicle2.packages)

        vehicle1.packages.remove(package1)
        vehicle2.packages.remove(package2)
        vehicle1.packages.append(package2)
        vehicle2.packages.append(package1)

    return solution

# Function to decide whether to accept the new solution
def accept_solution(current_cost, new_cost, temperature):
    if new_cost < current_cost:
        return True
    else:
        probability = math.exp((current_cost - new_cost) / temperature)
        return random.random() < probability


# Genetic Algorithm
def genetic_algorithm(packages, vehicles, population_size=50, mutation_rate=0.05, generations=500):
    population = initialize_population(packages, vehicles, population_size)

    for generation in range(generations):
        new_population = []

        # Elitism: Carry forward the best individual
        population.sort(key=lambda x: calculate_cost(x))
        new_population.append(population[0])  # Best individual

        while len(new_population) < population_size:
            parent1, parent2 = select_parents(population)
            offspring = crossover(parent1, parent2)
            mutate(offspring, mutation_rate)
            new_population.append(offspring)

        population = new_population

    # Return the best solution from the final population
    best_solution = min(population, key=lambda x: calculate_cost(x))
    return best_solution


# Initialize the population with random solutions
def initialize_population(packages, vehicles, population_size):
    population = []
    for _ in range(population_size):
        population.append(initialize_solution(packages, vehicles))
    return population


# Select parents using tournament selection
def select_parents(population):
    parent1 = min(random.sample(population, 3), key=lambda x: calculate_cost(x))
    parent2 = min(random.sample(population, 3), key=lambda x: calculate_cost(x))
    return parent1, parent2


# Crossover two parents to create an offspring
def crossover(parent1, parent2):
    crossover_point = random.randint(1, len(parent1) - 1)
    offspring = parent1[:crossover_point] + parent2[crossover_point:]
    return offspring


# Mutate an offspring by randomly swapping packages between vehicles
def mutate(offspring, mutation_rate):
    if random.random() < mutation_rate:
        vehicle1, vehicle2 = random.sample(offspring, 2)
        if vehicle1.packages and vehicle2.packages:
            package1 = random.choice(vehicle1.packages)
            package2 = random.choice(vehicle2.packages)

            vehicle1.packages.remove(package1)
            vehicle2.packages.remove(package2)
            vehicle1.packages.append(package2)
            vehicle2.packages.append(package1)


# Visualization function to display the solution
def visualize_solution(vehicles):
    for vehicle in vehicles:
        route = [(0, 0)]
        for p in vehicle.packages:
            route.append((p.x, p.y))
        route.append((0, 0))

        x_coords, y_coords = zip(*route)
        plt.plot(x_coords, y_coords, marker='o', label=f'Vehicle {vehicles.index(vehicle)+1}')

    plt.title("Package Delivery Routes")
    plt.xlabel("X Coordinate")
    plt.ylabel("Y Coordinate")
    legend = plt.legend()
    plt.grid(True)
    plt.show()

# Function to read package data from a file
def read_packages_from_file(filename):
    packages = []
    try:
        if not os.path.isabs(filename):
            filename = os.path.join(os.getcwd(), filename)

        with open(filename, 'r') as file:
            lines = file.readlines()
            for line in lines:
                x, y, weight, priority = map(int, line.strip().split(','))
                packages.append(Package(x, y, weight, priority))

        if not packages:
            print("No valid packages found in the file.")

    except FileNotFoundError:
        print(f"Error: The file '{filename}' was not found.")
    except Exception as e:
        print(f"Error reading file: {e}")

    return packages

# Main function to run the system
def main():
    num_vehicles = int(input("Enter the number of vehicles: "))
    vehicle_capacity = float(input("Enter the capacity of each vehicle (kg): "))
    vehicles = [Vehicle(vehicle_capacity) for _ in range(num_vehicles)]

    filename = "input.txt"
    packages = read_packages_from_file(filename)
    if not packages:
        print("No packages were loaded. Exiting program.")
        return
    #print("The capacity of the package is larger of capacity of vehicles")
    algorithm = input("Choose algorithm (sa/ga): ").strip().lower()
    if algorithm == "sa":
        solution = simulated_annealing(packages, vehicles)
    elif algorithm == "ga":
        solution = genetic_algorithm(packages, vehicles)
    else:
        print("Invalid algorithm choice.")
        return
    visualize_solution(solution)

if __name__ == "__main__":
    main()
