import sys
import os

# Add current directory to path so we can import rl_qlearning_trainer
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from rl_qlearning_trainer import plan_with_q_learning

def test_simple_path():
    # 5x5 grid, start (0,0), goal (0,4)
    # No obstacles
    grid = [[0 for _ in range(5)] for _ in range(5)]
    start = (0, 0)
    goal = (0, 4)
    
    print("Running RL planning on empty 5x5 grid...")
    result = plan_with_q_learning(
        grid=grid,
        start=start,
        goal=goal,
        episodes=1000, # Should be plenty for 5x5
        safety_margin=0
    )
    
    path = result.get("path", [])
    metrics = result.get("metrics", {})
    reached = metrics.get("reachedGoal", False)
    
    print(f"Path found: {path}")
    print(f"Reached Goal: {reached}")
    print(f"Path Length: {len(path)}")
    print(f"Total Reward: {metrics.get('totalReward')}")
    
    if reached and len(path) > 0:
        print("SUCCESS: RL found a path.")
    else:
        print("FAILURE: RL did not find a path.")

def test_trapped_start():
    # 5x5 grid
    # Start at (0,0)
    # Obstacles at (0,1) and (1,0)
    # Goal at (4,4)
    # Escape requires diagonal move to (1,1)
    grid = [[0 for _ in range(5)] for _ in range(5)]
    grid[0][1] = 1
    grid[1][0] = 1
    
    start = (0, 0)
    goal = (4, 4)
    
    print("\nRunning RL planning on TRAPPED start (needs diagonal escape)...")
    # Simulate exactly what frontend sends (no allow_corner_cutting)
    # We call the function directly, but we rely on the default being True in the function signature.
    # Let's verify the function signature default first.
    import inspect
    sig = inspect.signature(plan_with_q_learning)
    default_corner = sig.parameters['allow_corner_cutting'].default
    print(f"Function default for allow_corner_cutting: {default_corner}")

    result = plan_with_q_learning(
        grid=grid,
        start=start,
        goal=goal,
        episodes=3000, # Frontend default
        safety_margin=0,
        # allow_corner_cutting not passed, using default
    )
    
    path = result.get("path", [])
    metrics = result.get("metrics", {})
    reached = metrics.get("reachedGoal", False)
    
    print(f"Path found: {path}")
    print(f"Reached Goal: {reached}")
    
    if reached:
        print("SUCCESS: RL escaped the trap with 3000 episodes.")
    else:
        print("FAILURE: RL failed to escape with 3000 episodes.")

def test_wall_jump():
    print("\nRunning RL planning on WALL JUMP scenario...")
    # 3x3 grid with a wall in the middle row
    # S . .
    # # # #
    # . . G
    grid = [
        [0, 0, 0],
        [1, 1, 1],
        [0, 0, 0]
    ]
    start = (0, 0)
    goal = (2, 2)
    
    # Try to plan. It should FAIL to find a path if collision detection works.
    result = plan_with_q_learning(
        grid=grid,
        start=start,
        goal=goal,
        episodes=1000,
        safety_margin=0,
        allow_corner_cutting=True # Even with corner cutting, it shouldn't jump a solid wall
    )
    
    path = result.get("path", [])
    metrics = result.get("reachedGoal", False) # metrics is a dict, reachedGoal is inside it?
    # Wait, result structure: {'path': [], 'metrics': {'reachedGoal': ...}}
    metrics = result.get("metrics", {})
    reached = metrics.get("reachedGoal", False)
    
    print(f"Path found: {path}")
    print(f"Reached Goal: {reached}")
    
    if not reached and not path:
        print("SUCCESS: RL correctly blocked by the wall.")
    else:
        print("FAILURE: RL jumped over the wall!")

if __name__ == "__main__":
    test_trapped_start()
    test_wall_jump()
