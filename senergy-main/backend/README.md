# Backend (Node + Express + MongoDB)

## Env
Create `.env` in `backend/`:
```
PORT=5000
MONGODB_URI=mongodb://localhost:27017/pathfinder
ML_SERVICE_URL=http://localhost:8000
```

## Dev
```bash
cd backend
npm install
npm run dev
```

Proxies `/api/plan` to FastAPI and stores maps.
