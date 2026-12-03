from fastapi import FastAPI, Response
from pydantic import BaseModel
from typing import List, Tuple, Dict, Optional
from rl_qlearning_trainer import plan_with_q_learning
import time
import heapq
import math
import os
import json
import hashlib
from dotenv import load_dotenv

# Load environment variables from .env (if present)
load_dotenv()

app = FastAPI()

# Simple in-memory cache for Q-tables keyed by grid,start,goal
Q_CACHE: Dict[str, Dict] = {}
CACHE_DIR = os.path.join(os.path.dirname(__file__), ".cache")

def _ensure_cache_dir():
    try:
        os.makedirs(CACHE_DIR, exist_ok=True)
    except Exception:
        pass

def _key_for(req_grid: List[List[int]], start: Tuple[int, int], goal: Tuple[int, int]) -> str:
    hasher = hashlib.sha256()
    hasher.update(json.dumps({"grid": req_grid, "start": start, "goal": goal}).encode("utf-8"))
    return hasher.hexdigest()

def _cache_path(key: str) -> str:
    return os.path.join(CACHE_DIR, f"qcache_{key}.json")

def _load_q_from_disk(key: str) -> Dict:
    _ensure_cache_dir()
    path = _cache_path(key)
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r") as f:
            data = json.load(f)
        # keys are strings of "r,c"; convert to tuple keys
        q = {}
        for k, v in data.items():
            r, c = map(int, k.split(","))
            q[(r, c)] = list(map(float, v))
        return q
    except Exception:
        return {}

def _save_q_to_disk(key: str, qtable: Dict[Tuple[int, int], List[float]]):
    _ensure_cache_dir()
    path = _cache_path(key)
    try:
        # convert tuple keys to strings for json
        serializable = {f"{r},{c}": list(map(float, vals)) for (r, c), vals in qtable.items()}
        with open(path, "w") as f:
            json.dump(serializable, f)
    except Exception:
        pass

class PlanRequest(BaseModel):
    grid: List[List[int]]
    start: Tuple[int, int]
    goal: Tuple[int, int]
    episodes: int = 3000
    allowCornerCutting: bool = True
    strategy: str = "balanced"  # "length", "safety", "balanced"
    # 🔹 Default safety margin now 0 so paths with safety < 2 are allowed
    safetyMargin: int = 0  # Obstacle inflation buffer (0 = no inflation by default)


# 16-connected movement (22.5° angles for smooth paths)
ACTIONS_16 = [
    # Cardinal directions (cost = 1.0)
    (-1, 0), (1, 0), (0, -1), (0, 1),
    # Diagonal directions (cost = sqrt(2) ≈ 1.414)
    (-1, -1), (-1, 1), (1, -1), (1, 1),
    # 22.5° angles (cost ≈ 1.082)
    (-2, -1), (-2, 1), (2, -1), (2, 1),
    (-1, -2), (-1, 2), (1, -2), (1, 2),
]

# Step costs for 16-connected movement
STEP_COSTS_16 = {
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
    """
    Create an obstacle-inflated grid by expanding obstacles by 'margin' units.
    This implements the paper's "Obstacle Expansion Strategy" for hard safety margins.
    margin = 0 → no inflation, allows paths arbitrarily close to obstacles.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    inflated = [row[:] for row in grid]  # Deep copy
    
    if margin <= 0:
        return inflated

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:  # Original obstacle
                # Expand obstacle by margin in all directions
                for dr in range(-margin, margin + 1):
                    for dc in range(-margin, margin + 1):
                        nr, nc = r + dr, c + dc
                        if in_bounds(nr, nc, rows, cols):
                            inflated[nr][nc] = 1
    return inflated


def hybrid_heuristic(a: Tuple[int, int], b: Tuple[int, int], gamma: float = 0.7) -> float:
    """
    Hybrid heuristic combining Manhattan, Chebyshev, and Euclidean distances.
    Adaptive weights: gamma controls the blend (paper's approach).
    - gamma=1: Pure Manhattan
    - gamma=0.5: Balanced blend
    - gamma=0: Pure Euclidean
    """
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    
    # Manhattan distance
    manhattan = dx + dy
    
    # Chebyshev distance (max of components)
    chebyshev = max(dx, dy)
    
    # Euclidean distance
    euclidean = math.sqrt(dx * dx + dy * dy)
    
    # Weighted combination: prioritize Manhattan/Chebyshev for grid-based movement
    # but use Euclidean as a tiebreaker for smoother heuristic
    return gamma * manhattan + (1 - gamma) * chebyshev


def reconstruct_path(came_from: Dict[Tuple[int, int], Tuple[int, int]], current: Tuple[int, int]) -> List[Tuple[int, int]]:
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path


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


def compute_safety_score(path: List[Tuple[int, int]], grid: List[List[int]]) -> float:
    if not path:
        return 0.0
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    def min_dist_to_obstacle(r: int, c: int) -> int:
        best = 10**9
        for rr in range(rows):
            for cc in range(cols):
                if grid[rr][cc] == 1:
                    d = abs(rr - r) + abs(cc - c)
                    if d < best:
                        best = d
        return 0 if best == 10**9 else best
    dists = [min_dist_to_obstacle(r, c) for r, c in path]
    # Higher is safer; use mean distance
    if len(dists) == 0:
        return 0.0
    return sum(dists) / len(dists)


def run_aapf_like_planner(
    grid: List[List[int]],
    start: Tuple[int, int],
    goal: Tuple[int, int],
    allow_corner_cutting: bool = True,
    strategy: str = "balanced",
    # 🔹 Default safety margin 0 here as well
    safety_margin: int = 0,
) -> Dict:
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    start_time = time.perf_counter()
    
    # Inflate obstacles for hard safety margin (0 by default → no inflation)
    safe_grid = inflate_obstacles(grid, margin=safety_margin)
    
    open_set = []
    heapq.heappush(open_set, (0 + hybrid_heuristic(start, goal), 0, start))
    came_from: Dict[Tuple[int, int], Tuple[int, int]] = {}
    g_score = {start: 0}
    visited = set()

    while open_set:
        _, current_g, current = heapq.heappop(open_set)
        if current in visited:
            continue
        visited.add(current)
        if current == goal:
            path = reconstruct_path(came_from, current)
            end_time = time.perf_counter()
            return {
                "path": [[r, c] for r, c in path],
                "metrics": {
                    "pathLength": len(path),
                    "reachedGoal": True,
                    "numTurns": compute_num_turns(path),
                    "computeMs": (end_time - start_time) * 1000.0,
                    "safetyScore": compute_safety_score(path, grid),
                }
            }
        r, c = current
        # Use 16-connected movement for smooth paths
        for dr, dc in ACTIONS_16:
            nr, nc = r + dr, c + dc
            if not in_bounds(nr, nc, rows, cols) or not is_free(safe_grid, nr, nc):
                continue

            # 🔹 NEW: Check intermediate cells for "long" moves (Knight's moves)
            if abs(dr) == 2 or abs(dc) == 2:
                s_dr = 1 if dr > 0 else -1
                s_dc = 1 if dc > 0 else -1
                
                if abs(dr) == 1 and abs(dc) == 2:
                    m1_r, m1_c = r, c + s_dc
                    m2_r, m2_c = r + dr, c + s_dc
                elif abs(dr) == 2 and abs(dc) == 1:
                    m1_r, m1_c = r + s_dr, c
                    m2_r, m2_c = r + s_dr, c + dc
                else:
                    m1_r, m1_c = r, c
                    m2_r, m2_c = r, c
                
                if not in_bounds(m1_r, m1_c, rows, cols) or not is_free(safe_grid, m1_r, m1_c):
                    continue
                if not in_bounds(m2_r, m2_c, rows, cols) or not is_free(safe_grid, m2_r, m2_c):
                    continue
            
            # Get step cost from the 16-connected lookup
            step_cost = STEP_COSTS_16.get((dr, dc), 1.0)
            
            tentative_g = current_g + step_cost
            ns = (nr, nc)
            if ns not in g_score or tentative_g < g_score[ns]:
                came_from[ns] = current
                g_score[ns] = tentative_g
                f = tentative_g + hybrid_heuristic(ns, goal)
                heapq.heappush(open_set, (f, tentative_g, ns))
    
    # No path found
    end_time = time.perf_counter()
    return {
        "path": [[start[0], start[1]]],
        "metrics": {
            "pathLength": 1,
            "reachedGoal": False,
            "numTurns": 0,
            "computeMs": (end_time - start_time) * 1000.0,
            "safetyScore": 0.0,
        }
    }


@app.post("/plan/rl")
def plan_rl(req: PlanRequest):
    print(f"DEBUG: Received plan request. SafetyMargin: {req.safetyMargin}, CornerCutting: {req.allowCornerCutting}, Episodes: {req.episodes}")
    result = plan_with_q_learning(
        req.grid,
        req.start,
        req.goal,
        req.episodes,
        allow_corner_cutting=req.allowCornerCutting,
        strategy=req.strategy,
        safety_margin=req.safetyMargin,
    )
    return result


@app.post("/plan")
def plan(req: PlanRequest):
    print(f"DEBUG: Received plan request. SafetyMargin: {req.safetyMargin}, CornerCutting: {req.allowCornerCutting}, Episodes: {req.episodes}")
    # Build cache key from grid, start, goal and load cache from memory or disk
    key = _key_for(req.grid, req.start, req.goal)
    initial_q = Q_CACHE.get(key)
    if initial_q is None:
        initial_q = _load_q_from_disk(key)
    # RL result with warm start from cache when available
    rl = plan_with_q_learning(
        req.grid,
        req.start,
        req.goal,
        req.episodes,
        initial_q=initial_q,
        allow_corner_cutting=req.allowCornerCutting,
        strategy=req.strategy,
        safety_margin=req.safetyMargin,
    )
    # Store updated Q-table back into cache
    if isinstance(rl, dict) and "qtable" in rl:
        Q_CACHE[key] = rl["qtable"]
        _save_q_to_disk(key, rl["qtable"]) 
    # Compute safety score for RL path
    try:
        rl_path = rl.get("path", [])
        rl_path_tuples = [(p[0], p[1]) for p in rl_path]
        rl_safety = compute_safety_score(rl_path_tuples, req.grid)
        if "metrics" in rl and isinstance(rl["metrics"], dict):
            rl["metrics"]["safetyScore"] = rl_safety
        else:
            rl["metrics"] = {"safetyScore": rl_safety}
    except Exception:
        # leave safetyScore absent if something goes wrong
        pass
    # A* planner with improvements: 16-connected, hybrid heuristic, obstacle inflation
    aapf = run_aapf_like_planner(
        req.grid,
        req.start,
        req.goal,
        allow_corner_cutting=req.allowCornerCutting,
        strategy=req.strategy,
        safety_margin=req.safetyMargin,
    )
    # Normalize metrics to include required keys
    def ensure_metrics(m: Dict) -> Dict:
        base = {
            "pathLength": m.get("pathLength", 0),
            "reachedGoal": m.get("reachedGoal", False),
            "numTurns": m.get("numTurns", 0),
            "computeMs": m.get("computeMs", 0.0),
        }
        # Include safetyScore if available
        if "safetyScore" in m:
            base["safetyScore"] = m["safetyScore"]
        # Include totalReward if available (RL-specific)
        if "totalReward" in m:
            base["totalReward"] = m["totalReward"]
        return base

    response = {
        "aapf": {
            "path": aapf.get("path", []),
            "metrics": ensure_metrics(aapf.get("metrics", {})),
        },
        "rl": {
            "path": rl.get("path", []),
            "metrics": ensure_metrics(rl.get("metrics", {})),
        }
    }
    return response


@app.get("/")
def root():
    return {"status": "ok", "message": "ML service running. POST /plan with JSON to compute paths."}


@app.get("/favicon.ico")
def favicon():
    # Return no content for favicon requests
    return Response(status_code=204)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
