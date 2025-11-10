import heapq
import time

class PriorityQueue:
    def __init__(self):
        self.elements = []

    def empty(self):
        return len(self.elements) == 0

    def put(self, item, priority):
        heapq.heappush(self.elements, (priority, item))

    def get(self):
        return heapq.heappop(self.elements)[1]

def heuristic(a, b):
    (x1, y1) = a
    (x2, y2) = b
    return abs(x1 - x2) + abs(y1 - y2)

class Graph:
    def __init__(self, grid):
        self.grid = grid
        self.width = len(grid[0])
        self.height = len(grid)

    def in_bounds(self, id):
        (x, y) = id
        return 0 <= x < self.width and 0 <= y < self.height

    def passable(self, id):
        return self.grid[id[1]][id[0]] != '%'

    def neighbors(self, id):
        (x, y) = id
        results = [(x+1, y), (x, y-1), (x-1, y), (x, y+1)]
        results = filter(self.in_bounds, results)
        results = filter(self.passable, results)
        return results

    def cost(self, current, next):
        return 1

def a_star_search(graph, start, goal):
    frontier = PriorityQueue()
    frontier.put(start, 0)
    came_from = {}
    cost_so_far = {}
    came_from[start] = None
    cost_so_far[start] = 0

    while not frontier.empty():
        current = frontier.get()

        if current == goal:
            break

        for next in graph.neighbors(current):
            new_cost = cost_so_far[current] + graph.cost(current, next)
            if next not in cost_so_far or new_cost < cost_so_far[next]:
                cost_so_far[next] = new_cost
                priority = new_cost + heuristic(goal, next)
                frontier.put(next, priority)
                came_from[next] = current

    return came_from, cost_so_far

def uniform_cost_search(graph, start, goal):
    frontier = PriorityQueue()
    frontier.put(start, 0)
    came_from = {}
    cost_so_far = {}
    came_from[start] = None
    cost_so_far[start] = 0

    while not frontier.empty():
        current = frontier.get()

        if current == goal:
            break

        for next in graph.neighbors(current):
            new_cost = cost_so_far[current] + graph.cost(current, next)
            if next not in cost_so_far or new_cost < cost_so_far[next]:
                cost_so_far[next] = new_cost
                priority = new_cost
                frontier.put(next, priority)
                came_from[next] = current

    return came_from, cost_so_far

def reconstruct_path(came_from, start, goal):
    current = goal
    path = []
    while current != start:
        path.append(current)
        current = came_from[current]
    path.append(start)
    path.reverse()
    return path

def print_map(grid, path):
    temp_grid = [list(row) for row in grid]

    for step in path:
        x, y = step
        print("\033c", end="")
        temp_grid[y][x] = 'P'

        for row in temp_grid:
            print("".join(row))
        
        time.sleep(0.2)
        if temp_grid[y][x] != '%': 
            temp_grid[y][x] = ' '  


def find_closest_goal(start, goals, graph):
    closest_goal = None
    min_cost = float('inf')
    for goal in goals:
        _, cost_so_far = a_star_search(graph, start, goal)
        if goal in cost_so_far and cost_so_far[goal] < min_cost:
            closest_goal = goal
            min_cost = cost_so_far[goal]
    return closest_goal

def find_corners(grid):
    corners = []
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0

    for y in range(1, rows-1):
        for x in range(1, cols-1):
            if grid[y][x] == ' ':
                corners.append((x, y))
                break
        else:
            continue
        break
    
    for y in range(1, rows-1):
        for x in range(cols-2, 0, -1):
            if grid[y][x] == ' ':
                corners.append((x, y))
                break
        else:
            continue
        break
    
    for y in range(rows-2, 0, -1):
        for x in range(1, cols-1):
            if grid[y][x] == ' ':
                corners.append((x, y))
                break
        else:
            continue
        break

    for y in range(rows-2, 0, -1):
        for x in range(cols-2, 0, -1):
            if grid[y][x] == ' ':
                corners.append((x, y))
                break
        else:
            continue
        break

    return corners

def add_corners(goals, corners, grid):
    for corner in corners:
        if grid[corner[1]][corner[0]] != '.' and corner not in goals:
            goals.append(corner)

def main(input_file, algorithm):
    with open(input_file, 'r') as file:
        grid = [list(line.rstrip()) for line in file]
    
    start = None
    goals = []
    for y, row in enumerate(grid):
        for x, char in enumerate(row):
            if char == 'P':
                start = (x, y)
            elif char == '.':
                goals.append((x, y))

    corners = find_corners(grid)
    add_corners(goals, corners, grid)
    graph = Graph(grid)

    total_path = [start]
    current_start = start

    while goals:
        closest_goal = find_closest_goal(current_start, goals, graph)
        if closest_goal is None:
            break

        if algorithm.lower() == "a*":
            came_from, _ = a_star_search(graph, current_start, closest_goal)
        else:
            came_from, _ = uniform_cost_search(graph, current_start, closest_goal)
        
        partial_path = reconstruct_path(came_from, current_start, closest_goal)
        if total_path and partial_path:
            partial_path = partial_path[1:]
        total_path.extend(partial_path)
        path = reconstruct_path(came_from, current_start, closest_goal)
        print_map(grid, path)

        current_start = closest_goal

        x, y = closest_goal
        grid[y][x] = ' '
        goals.remove(closest_goal)
        x, y = start
        grid[y][x] = ' ' 
        start = closest_goal

    directions = path_to_directions(total_path)
    print("Actions:", directions)
    print("Total Cost:", len(total_path) - 1)


def path_to_directions(path):
    directions = []
    for i in range(1, len(path)):
        x1, y1 = path[i-1]
        x2, y2 = path[i]
        if x2 > x1:
            directions.append("East")
        elif x2 < x1:
            directions.append("West")
        elif y2 > y1:
            directions.append("South")
        elif y2 < y1:
            directions.append("North")
    return directions

if __name__ == "__main__":
    input_file = input("Enter the path to the map: ")
    algorithm = input("Enter the algorithm (A*/UCS): ")
    main(input_file, algorithm)