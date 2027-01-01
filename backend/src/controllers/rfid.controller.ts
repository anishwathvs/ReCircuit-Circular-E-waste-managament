import { Request, Response } from 'express';
import { prisma } from '../config/db.js';

export const recordScan = async (
  req: Request,
  res: Response
) => {
  try {
    const uid = String(req.body.uid || '')
      .trim()
      .toUpperCase();

    if (!/^(?:[0-9A-F]{8}|[0-9A-F]{14}|[0-9A-F]{20})$/.test(uid)) {
      return res.status(400).json({
        message: 'Valid RFID UID is required',
      });
    }

    const tag = await prisma.rfidTag.findUnique({
      where: { uid },
    });

    if (!tag) {
      return res.status(404).json({
        message: 'RFID tag not registered',
        uid,
      });
    }

    const scan = await prisma.rfidScanEvent.create({
      data: {
        tagId: tag.id,
        scannerId: 'ESP32-01',
        location: 'ECO-TRAP Station',
      },
      include: {
        tag: true,
      },
    });

    return res.status(201).json({
      success: true,
      message: 'RFID scan recorded successfully',
      scan,
    });

  } catch (error) {
    console.error('RFID scan error:', error);

    return res.status(500).json({
      message: 'Failed to record RFID scan',
    });
  }
};

export const getScans = async (
  req: Request,
  res: Response
) => {
  try {
    const scans = await prisma.rfidScanEvent.findMany({
      include: {
        tag: true,
      },
      orderBy: {
        scannedAt: 'desc',
      },
      take: 50,
    });

    return res.json({
      success: true,
      scans,
    });

  } catch (error) {
    console.error('RFID history error:', error);

    return res.status(500).json({
      message: 'Failed to retrieve RFID scans',
    });
  }
};