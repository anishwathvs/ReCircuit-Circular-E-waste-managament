# ECO-TRAP Wiring Guide

| RC522 Pin | ESP32 Pin | Wire Colour |
|---|---|---|
| SDA | GPIO 5 | Red |
| SCK | GPIO 18 | Blue |
| MOSI | GPIO 23 | Green |
| MISO | GPIO 19 | Grey/White |
| IRQ | Not connected | None |
| GND | GND | Green |
| RST | GPIO 22 | Orange |
| 3.3V | 3V3 | Purple |

Board: ESP32 Dev Module
Library: MFRC522 by GithubCommunity
Serial Monitor: 115200 baud

Disconnect USB before changing wires.
Never power RC522 using 5V.
Use a 2.4 GHz Wi-Fi network.
