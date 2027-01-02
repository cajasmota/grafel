import mongoose from 'mongoose';

const r = 'Customer';
const settings = new mongoose.Schema({
  type: String,
  status: { type: String, default: { ref: 'Customer' } },
  plain: { ref: 'Customer' },
  unknown: { type: String, ref: pick() },
  named: { type: String, ref: r },
  kind: { type: { type: String }, owner: { type: String, ref: 'Product' } },
});
export const Settings = mongoose.model('Settings', settings);
