from typing import List, Tuple, Dict, Optional
import random
import time
import os
import math

# 16-connected movement for smooth autonomous vehicle paths (22.5° angles)
ACTIONS = [
    # Cardinal directions (cost = 1.0)
    (-1, 0), (1, 0), (0, -1), (0, 1),
    # Diagonal directions (cost = sqrt(2) ≈ 1.414)
    (-1, -1), (-1, 1), (1, -1), (1, 1),
    # 22.5° angles (cost ≈ 1.082)
    (-2, -1), (-2, 1), (2, -1), (2, 1),
    (-1, -2), (-1, 2), (1, -2), (1, 2),
]

# Step costs for 16-connected movement
STEP_COSTS = {
    (-1, 0): 1.0,      # Cardinal
    (1, 0): 1.0,
    (0, -1): 1.0,
    (0, 1): 1.0,
    (-1, -1): math.sqrt(2),  # Diagonal
    (-1, 1): math.sqrt(2),
    (1, -1): math.sqrt(2),
    (1, 1): math.sqrt(2),
    (-2, -1): math.sqrt(5),  # 22.5° angle
    (-2, 1): math.sqrt(5),
    (2, -1): math.sqrt(5),
    (2, 1): math.sqrt(5),
    (-1, -2): math.sqrt(5),
    (-1, 2): math.sqrt(5),
    (1, -2): math.sqrt(5),
    (1, 2): math.sqrt(5),
}

def in_bounds(r: int, c: int, rows: int, cols: int) -> bool:
    return 0 <= r < rows and 0 <= c < cols

def is_free(grid: List[List[int]], r: int, c: int) -> bool:
    return grid[r][c] == 0

def inflate_obstacles(grid: List[List[int]], margin: int = 0) -> List[List[int]]:
    """Inflate obstacles by margin units for hard safety boundaries."""
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    inflated = [row[:] for row in grid]
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                for dr in range(-margin, margin + 1):
                    for dc in range(-margin, margin + 1):
                        nr, nc = r + dr, c + dc
                        if in_bounds(nr, nc, rows, cols):
                            inflated[nr][nc] = 1
    return inflated

def can_move(grid: List[List[int]], rows: int, cols: int, state: Tuple[int, int], dr: int, dc: int, allow_corner_cutting: bool) -> Tuple[Tuple[int, int], bool]:
    nr, nc = state[0] + dr, state[1] + dc
    if not in_bounds(nr, nc, rows, cols) or not is_free(grid, nr, nc):
        return state, False
    # For diagonal moves, prevent cutting corners through obstacles
    if dr != 0 and dc != 0:
        # Check for corner cutting (adjacent cells)
        ar, ac = state[0] + dr, state[1]
        br, bc = state[0], state[1] + dc
        adj_a_free = in_bounds(ar, ac, rows, cols) and is_free(grid, ar, ac)
        adj_b_free = in_bounds(br, bc, rows, cols) and is_free(grid, br, bc)
        
        # If corner cutting is not allowed, both must be free
        if not allow_corner_cutting and not (adj_a_free and adj_b_free):
            return state, False
            
        # 🔹 NEW: For "long" moves (e.g. Knight's moves), check intermediate cells to prevent jumping over walls
        if abs(dr) == 2 or abs(dc) == 2:
            # We need to check TWO intermediate cells.
            # Example: (1, 2) moves 1 down, 2 right.
            # It passes through (0, 1) [adjacent] and (1, 1) [diagonal].
            # Both must be free to avoid jumping through a wall.
            
            # 1. The "Adjacent" intermediate
            # If |dr|=1, |dc|=2: adjacent is (r, c + sign(dc))
            # If |dr|=2, |dc|=1: adjacent is (r + sign(dr), c)
            
            # 2. The "Diagonal" intermediate
            # This is the one we checked before: (r + sign(dr), c + sign(dc)) if we consider the major step?
            # Actually, for (1, 2):
            # Adj: (r, c+1)
            # Diag: (r+1, c+1)
            
            s_dr = 1 if dr > 0 else -1
            s_dc = 1 if dc > 0 else -1
            
            if abs(dr) == 1 and abs(dc) == 2:
                # Move (1, 2) or (-1, 2) etc.
                # Intermediates: (0, 1) and (1, 1) relative to start
                m1_r, m1_c = state[0], state[1] + s_dc # (r, c+1)
                m2_r, m2_c = state[0] + dr, state[1] + s_dc # (r+1, c+1)
            elif abs(dr) == 2 and abs(dc) == 1:
                # Move (2, 1) or (-2, 1) etc.
                # Intermediates: (1, 0) and (1, 1) relative to start
                m1_r, m1_c = state[0] + s_dr, state[1] # (r+1, c)
                m2_r, m2_c = state[0] + s_dr, state[1] + dc # (r+1, c+1)
            else:
                # Should not happen for Knight moves, but fallback
                m1_r, m1_c = state[0], state[1]
                m2_r, m2_c = state[0], state[1]

            # Check both
            if not in_bounds(m1_r, m1_c, rows, cols) or not is_free(grid, m1_r, m1_c):
                return state, False
            if not in_bounds(m2_r, m2_c, rows, cols) or not is_free(grid, m2_r, m2_c):
                return state, False

    return (nr, nc), True

# 🔹 MODIFIED FUNCTION — now returns actual safety (0, 1, 2, ...)
def local_safety(grid: List[List[int]], r: int, c: int) -> int:
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    best = 10**9

    for rr in range(rows):
        for cc in range(cols):
            if grid[rr][cc] == 1:
                d = abs(rr - r) + abs(cc - c)
                if d < best:
                    best = d

    if best == 10**9:
        return max(rows, cols)

    return best  # ✔ no minimum enforced

def plan_with_q_learning(
    grid: List[List[int]],
    start: Tuple[int, int],
    goal: Tuple[int, int],
    episodes: int = 3000,
    initial_q: Optional[Dict[Tuple[int, int], List[float]]] = None,
    allow_corner_cutting: bool = True,
    strategy: str = "balanced",
    safety_margin: int = 0,
) -> Dict:
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    start_state = (start[0], start[1])
    goal_state = (goal[0], goal[1])

    # Inflate obstacles for hard safety margins
    safe_grid = inflate_obstacles(grid, margin=safety_margin)

    # Q-table: dict[(r,c)][action_index] -> value (16 actions now)
    Q: Dict[Tuple[int, int], List[float]] = initial_q.copy() if initial_q else {}
    for r in range(rows):
        for c in range(cols):
            if is_free(grid, r, c):
                if (r, c) not in Q:
                    Q[(r, c)] = [0.0 for _ in range(len(ACTIONS))]

    alpha = float(os.getenv("QL_ALPHA", "0.6"))
    gamma = float(os.getenv("QL_GAMMA", "0.98"))
    epsilon_start = float(os.getenv("QL_EPSILON_START", "1.0"))
    epsilon_end = float(os.getenv("QL_EPSILON_END", "0.05"))
    epsilon_decay_steps = max(1000, episodes // 2)

    def step(state: Tuple[int, int], action_idx: int) -> Tuple[Tuple[int, int], float, bool]:
        dr, dc = ACTIONS[action_idx]
        new_state, ok = can_move(safe_grid, rows, cols, state, dr, dc, allow_corner_cutting)
        if not ok:
            invalid_penalty = float(os.getenv("QL_INVALID_PENALTY", "-1.0"))
            return state, invalid_penalty, False
        if new_state == goal_state:
            goal_reward = float(os.getenv("QL_GOAL_REWARD", "10.0"))
            return new_state, goal_reward, True
        step_cost = STEP_COSTS.get((dr, dc), 1.0)
        reward = float(os.getenv("QL_STEP_PENALTY", "-0.1")) * step_cost

        # safety-based reward shaping
        if strategy in ("balanced", "safety"):
            d = local_safety(grid, new_state[0], new_state[1])
            norm = max(rows, cols)                
            safety_bal = float(os.getenv("QL_SAFETY_BONUS_BALANCED", "0.02"))
            safety_saf = float(os.getenv("QL_SAFETY_BONUS_SAFETY", "0.05"))
            safety_bonus = (d / norm) * (safety_bal if strategy == "balanced" else safety_saf)
            reward += safety_bonus

        return new_state, reward, False

    start_time = time.perf_counter()
    for ep in range(episodes):
        epsilon = max(epsilon_end, epsilon_start * (1.0 - ep / epsilon_decay_steps))
        state = start_state
        visited_ep = set()
        max_steps = rows * cols * 4

        for _ in range(max_steps):
            if state not in Q:
                Q[state] = [0.0 for _ in range(len(ACTIONS))]
            if random.random() < epsilon:
                a = random.randrange(len(ACTIONS))
            else:
                a = max(range(len(ACTIONS)), key=lambda i: Q[state][i])

            next_state, reward, done = step(state, a)
            best_next = max(Q[next_state]) if next_state in Q else 0.0
            Q[state][a] = (1 - alpha) * Q[state][a] + alpha * (reward + gamma * best_next)

            state = next_state
            if state in visited_ep:
                break
            visited_ep.add(state)
            if done:
                break

    # Derive greedy path after learning
    path = [start_state]
    visited = set([start_state])
    reached = False
    for _ in range(rows * cols * 6):
        s = path[-1]
        if s == goal_state:
            reached = True
            break
        if s not in Q:
            Q[s] = [0.0 for _ in range(len(ACTIONS))]
        a = max(range(len(ACTIONS)), key=lambda i: Q[s][i])
        dr, dc = ACTIONS[a]
        ns, ok = can_move(grid, rows, cols, s, dr, dc, allow_corner_cutting)
        if not ok:
            break
        if ns in visited:
            break
        path.append(ns)
        visited.add(ns)

    end_time = time.perf_counter()

    metrics = {
        "pathLength": len(path),
        "reachedGoal": reached,
        "numTurns": compute_num_turns(path),
        "computeMs": (end_time - start_time) * 1000.0,
        "totalReward": compute_total_reward(path, reached),
    }
    return {"path": [[r, c] for r, c in path], "metrics": metrics, "qtable": Q}

def compute_num_turns(path: List[Tuple[int, int]]) -> int:
    if len(path) < 3:
        return 0
    turns = 0
    prev_dir = None
    for i in range(1, len(path)):
        dr = path[i][0] - path[i - 1][0]
        dc = path[i][1] - path[i - 1][1]
        cur_dir = (dr, dc)
        if prev_dir is not None and cur_dir != prev_dir:
            turns += 1
        prev_dir = cur_dir
    return turns

def compute_total_reward(path: List[Tuple[int, int]], reached_goal: bool) -> float:
    if not path or len(path) < 2:
        goal_reward = float(os.getenv("QL_GOAL_REWARD", "10.0"))
        return goal_reward if reached_goal else 0.0
    steps = len(path) - 1
    step_pen = float(os.getenv("QL_STEP_PENALTY", "-0.02"))
    total = step_pen * steps
    if reached_goal:
        goal_reward = float(os.getenv("QL_GOAL_REWARD", "10.0"))
        total += goal_reward
    return total
