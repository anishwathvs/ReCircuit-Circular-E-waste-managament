# ReCircuit ECO-TRAP Junior Setup Guide

## 1. Required software

- Git
- Node.js LTS
- Visual Studio Code
- Arduino IDE

## 2. Clone the project

git clone -b ecotrap-integration https://github.com/anishwathvs/ReCircuit-Circular-E-waste-managament.git

cd ReCircuit-Circular-E-waste-managament

## 3. Backend setup

cd backend
npm.cmd ci
Copy-Item .env.example .env

Configure the .env file using authorised credentials
provided privately by the project owner.

Required configuration includes DATABASE_URL, DIRECT_URL,
JWT secrets, RFID_API_KEY and PORT=5001.

npx.cmd prisma validate
npx.cmd prisma generate
npm.cmd run dev

Check http://localhost:5001/api/health

Do not reset or reseed the existing Neon database.
The RFID tables are already created in the original database.

## 4. Frontend setup

Open another terminal from the project root.

cd frontend
npm.cmd ci
$env:VITE_API_BASE_URL = "http://localhost:5001"
npm.cmd run dev

Open http://localhost:5173

Log in using authorised administrator credentials.

Open http://localhost:5173/dashboard/admin/rfid

## 5. Hardware setup

Required components:
- ESP32 DevKit V1
- MFRC522 RC522 RFID reader
- RFID tag
- Seven jumper wires
- USB data cable

Refer to hardware/WIRING.md for wiring connections.

## 6. Arduino IDE

ESP32 Board Manager URL:
https://espressif.github.io/arduino-esp32/package_esp32_index.json

Install ESP32 by Espressif Systems.
Install MFRC522 by GithubCommunity.

Board: ESP32 Dev Module
Port: Select detected COM port
Serial Monitor: 115200 baud

## 7. Firmware

Open hardware/ECO_TRAP_RFID/ECO_TRAP_RFID.ino

Make a private copy outside the Git repository.

Configure:
- Wi-Fi SSID
- Wi-Fi password
- Backend laptop IPv4 address
- RFID API key matching backend .env

Run ipconfig to find the laptop IPv4 address.

ESP32 and laptop must be on the same reachable network.

Upload the firmware and open Serial Monitor.

## 8. RFID registration

Original demonstration tag UID: 408C9153
Device name: Demo Laptop
Device type: Laptop

For a new tag, obtain its UID from Serial Monitor.

From the backend folder run:
npx.cmd prisma studio

Open RfidTag and register the new UID, deviceName
and deviceType. Allow default ID and timestamp generation.

## 9. Test the system

Start backend and frontend.
Log in as administrator.
Open ECO-TRAP dashboard.
Power the ESP32.
Scan the registered RFID tag.

Expected result:
HTTP Response Code: 201
SUCCESS!

The dashboard should display the new scan automatically.

## 10. Troubleshooting

HTTP 401: Check RFID API key.
HTTP 404: Check tag registration and endpoint.
HTTP 500: Check backend logs and Neon connectivity.
Wi-Fi failure: Check credentials and 2.4 GHz network.
RFID version 0x0: Check wiring and 3.3V power.
Connection failure: Check laptop IP, firewall and backend.
Node not recognised: Check Node.js PATH.
EADDRINUSE: Check whether backend is already running.

## 11. Security

Never commit actual .env files or Arduino credentials.
Share authorised development credentials privately.
Rotate previously exposed credentials.
Use HTTP only on trusted local demonstration networks.
Production requires HTTPS and restricted scan-history access.
Do not reset or reseed the shared database.

## 12. Architecture

RFID Tag -> RC522 -> ESP32 -> Wi-Fi -> Express API
-> Prisma -> Neon PostgreSQL -> React Admin Dashboard
