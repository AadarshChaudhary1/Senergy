const express = require('express');
const cors = require('cors');
const mongoose = require('mongoose');
const dotenv = require('dotenv');
const axios = require('axios');
const MapModel = require('../models/Map');

dotenv.config();

const app = express();
const PORT = process.env.PORT || 5000;
const MONGODB_URI = process.env.MONGODB_URI || 'mongodb://localhost:27017/pathfinder';
const ML_SERVICE_URL = process.env.ML_SERVICE_URL || 'http://localhost:8000';

app.use(express.json({ limit: '1mb' }));
app.use(cors({
  origin: ['http://localhost:5173', 'http://localhost:3000', 'http://127.0.0.1:5173'],
  methods: ['GET', 'POST', 'OPTIONS'],
  credentials: true
}));

mongoose.connect(MONGODB_URI).then(() => {
  console.log('MongoDB connected');
}).catch(err => {
  console.error('MongoDB connection error:', err.message);
});

app.post('/api/plan', async (req, res) => {
  try {
    const { grid, start, goal, episodes, safetyMargin, allowCornerCutting } = req.body;
    if (!grid || !Array.isArray(grid) || grid.length === 0) {
      return res.status(400).json({ error: 'Invalid grid' });
    }
    if (!start || !Array.isArray(start) || start.length !== 2) {
      return res.status(400).json({ error: 'Invalid start' });
    }
    if (!goal || !Array.isArray(goal) || goal.length !== 2) {
      return res.status(400).json({ error: 'Invalid goal' });
    }

    const response = await axios.post(`${ML_SERVICE_URL}/plan`, {
      grid,
      start,
      goal,
      episodes: episodes || 3000,
      safetyMargin: safetyMargin !== undefined ? safetyMargin : 2,
      allowCornerCutting: allowCornerCutting !== undefined ? allowCornerCutting : true
    });
    res.json(response.data);
  } catch (err) {
    console.error('Plan error:', err.message);
    res.status(500).json({ error: 'Failed to plan path' });
  }
});

app.post('/api/maps', async (req, res) => {
  try {
    const { grid, start, goal } = req.body;
    const doc = await MapModel.create({
      grid,
      start: { row: start.row, col: start.col },
      goal: { row: goal.row, col: goal.col },
    });
    res.json({ id: doc._id });
  } catch (err) {
    console.error('Save map error:', err.message);
    res.status(500).json({ error: 'Failed to save map' });
  }
});

app.get('/api/maps/:id', async (req, res) => {
  try {
    const { id } = req.params;
    const doc = await MapModel.findById(id);
    if (!doc) return res.status(404).json({ error: 'Map not found' });
    res.json({
      grid: doc.grid,
      start: doc.start,
      goal: doc.goal,
      createdAt: doc.createdAt,
    });
  } catch (err) {
    console.error('Get map error:', err.message);
    res.status(500).json({ error: 'Failed to get map' });
  }
});

app.listen(PORT, () => {
  console.log(`Backend listening on port ${PORT}`);
});
