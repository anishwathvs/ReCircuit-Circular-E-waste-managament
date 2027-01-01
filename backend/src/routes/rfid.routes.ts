import { Router } from 'express';
import {
  recordScan,
  getScans,
} from '../controllers/rfid.controller.js';
import { authenticateJWT } from '../middleware/auth.js';

const router = Router();

router.post('/scan', (req, res, next) => {
  const apiKey = process.env.RFID_API_KEY;

  if (!apiKey || req.headers['x-api-key'] !== apiKey) {
    res.status(401).json({
      message: 'Unauthorized RFID scanner',
    });
    return;
  }

  next();
}, recordScan);

router.get('/scans', authenticateJWT, getScans);

export default router;