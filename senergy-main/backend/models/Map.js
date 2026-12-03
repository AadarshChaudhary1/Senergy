const mongoose = require('mongoose');

const MapSchema = new mongoose.Schema({
  grid: { type: [[Number]], required: true },
  start: { row: { type: Number, required: true }, col: { type: Number, required: true } },
  goal: { row: { type: Number, required: true }, col: { type: Number, required: true } },
  createdAt: { type: Date, default: Date.now }
});

module.exports = mongoose.model('Map', MapSchema);
