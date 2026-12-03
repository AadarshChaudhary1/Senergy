# ML Service (FastAPI)

## Setup

### Linux/Mac
```bash
cd ml-service
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Windows (PowerShell)
```powershell
cd ml-service
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Note:** If you get an execution policy error on Windows, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Exposes `/plan` that returns AAPF* (A* placeholder) and RL (Q-learning) results.

## Environment configuration (RL rewards)
Set these variables to customize RL behavior:

```
# Learning params
QL_ALPHA=0.6
QL_GAMMA=0.98
QL_EPSILON_START=0.4
QL_EPSILON_END=0.05

# Rewards
QL_STEP_PENALTY=-0.02
QL_GOAL_REWARD=10.0
QL_INVALID_PENALTY=-1.0
QL_SAFETY_BONUS_BALANCED=0.02
QL_SAFETY_BONUS_SAFETY=0.05
```

Create a `.env` file and export before starting:

```bash
cd ml-service
export $(grep -v '^#' .env | xargs -d '\n')
uvicorn main:app --reload --port 8000
```
