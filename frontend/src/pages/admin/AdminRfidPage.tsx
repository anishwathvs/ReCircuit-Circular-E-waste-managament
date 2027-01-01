
import React, { useEffect, useState } from 'react';
import {
  Laptop,
  ScanLine,
  Radio,
  MapPin,
  Clock,
  RefreshCw,
  Activity,
  CheckCircle,
} from 'lucide-react';
import { api } from '../../services/api';

interface RfidScan {
  id: string;
  scannerId: string;
  location: string;
  scannedAt: string;
  tag: {
    id: string;
    uid: string;
    deviceName: string;
    deviceType: string;
  };
}

export const AdminRfidPage: React.FC = () => {
  const [scans, setScans] = useState<RfidScan[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [lastUpdated, setLastUpdated] = useState('');

  useEffect(() => {
    let active = true;
    let timer: ReturnType<typeof setTimeout>;

    const fetchScans = async () => {
      try {
        const data = await api.getRfidScans();

        if (active) {
          setScans(data.scans || []);
          setError('');
          setLastUpdated(new Date().toLocaleTimeString('en-IN', {
            timeZone: 'Asia/Kolkata',
          }));
        }
      } catch (err) {
        if (active) {
          setError(
            err instanceof Error
              ? err.message
              : 'Unable to retrieve RFID scans'
          );
        }
      } finally {
        if (active) {
          setLoading(false);
          timer = setTimeout(fetchScans, 3000);
        }
      }
    };

    fetchScans();

    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, []);

  const latestScan = scans[0];

  const uniqueDevices = new Set(
    scans.map((scan) => scan.tag.uid)
  ).size;

  const formatDate = (date: string) =>
    new Date(date).toLocaleString('en-IN', {
      timeZone: 'Asia/Kolkata',
      dateStyle: 'medium',
      timeStyle: 'medium',
    });

  return (
    <div className="space-y-6">

      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-[#084D36]">
            ECO-TRAP Monitoring
          </h1>

          <p className="text-sm text-[#6B756E] mt-2">
            RFID-enabled e-waste tracking system
          </p>
        </div>

        <div className="flex items-center gap-2 bg-white border border-[#E5EBE5] px-4 py-2 rounded-xl">
          <span
            className={`w-2.5 h-2.5 rounded-full ${
              error
                ? 'bg-red-500'
                : loading
                ? 'bg-yellow-500'
                : 'bg-green-500 animate-pulse'
            }`}
          />

          <span className="text-sm font-semibold">
            {error
              ? 'Connection Error'
              : loading
              ? 'Connecting'
              : 'Live Monitoring'}
          </span>
        </div>
      </div>

      {/* Error Message */}
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 p-4 rounded-xl">
          {error}
          <p className="text-xs mt-1">
            Retrying automatically. Displayed records may be outdated.
          </p>
        </div>
      )}

      {/* Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">

        <div className="bg-white border border-[#E5EBE5] rounded-2xl p-5">
          <ScanLine className="text-[#16834D] w-7 h-7 mb-3" />

          <p className="text-sm text-gray-500">
            Recent Scan Records
          </p>

          <h2 className="text-3xl font-bold text-[#084D36]">
            {scans.length}
          </h2>
        </div>

        <div className="bg-white border border-[#E5EBE5] rounded-2xl p-5">
          <Laptop className="text-[#16834D] w-7 h-7 mb-3" />

          <p className="text-sm text-gray-500">
            Unique Devices in Recent Scans
          </p>

          <h2 className="text-3xl font-bold text-[#084D36]">
            {uniqueDevices}
          </h2>
        </div>

        <div className="bg-white border border-[#E5EBE5] rounded-2xl p-5">
          <Activity className="text-[#16834D] w-7 h-7 mb-3" />

          <p className="text-sm text-gray-500">
            Data Connection
          </p>

          <h2 className="text-xl font-bold text-[#084D36]">
            {error ? 'Unavailable' : loading ? 'Loading' : 'Connected'}
          </h2>
        </div>

      </div>

      {/* Latest Scan */}
      <div className="bg-white border border-[#E5EBE5] rounded-2xl p-6">

        <h2 className="text-xl font-bold text-[#084D36] mb-5">
          Latest Detected Device
        </h2>

        {latestScan ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">

            <div className="bg-[#EBF8E9] rounded-2xl p-6 flex flex-col items-center justify-center">

              <Laptop className="w-20 h-20 text-[#084D36] mb-4" />

              <h3 className="text-2xl font-bold text-[#084D36]">
                {latestScan.tag.deviceName}
              </h3>

              <p className="text-gray-600 mt-1">
                {latestScan.tag.deviceType}
              </p>

              <div className="flex items-center gap-2 text-green-700 mt-4 font-semibold">
                <CheckCircle className="w-5 h-5" />
                Scan Recorded
              </div>

            </div>

            <div className="space-y-4">

              <div className="flex items-center gap-3">
                <ScanLine className="text-[#16834D] w-5 h-5" />
                <div>
                  <p className="text-xs text-gray-500">RFID UID</p>
                  <p className="font-bold">
                    {latestScan.tag.uid}
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <Radio className="text-[#16834D] w-5 h-5" />
                <div>
                  <p className="text-xs text-gray-500">Scanner ID</p>
                  <p className="font-bold">
                    {latestScan.scannerId}
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <MapPin className="text-[#16834D] w-5 h-5" />
                <div>
                  <p className="text-xs text-gray-500">Location</p>
                  <p className="font-bold">
                    {latestScan.location}
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <Clock className="text-[#16834D] w-5 h-5" />
                <div>
                  <p className="text-xs text-gray-500">
                    Last Scanned (IST)
                  </p>
                  <p className="font-bold">
                    {formatDate(latestScan.scannedAt)}
                  </p>
                </div>
              </div>

            </div>
          </div>
        ) : (
          <p className="text-gray-500 py-8 text-center">
            {loading
              ? 'Loading RFID records...'
              : error
              ? 'Unable to load RFID records.'
              : 'Waiting for an RFID scan...'}
          </p>
        )}

      </div>

      {/* Scan History */}
      <div className="bg-white border border-[#E5EBE5] rounded-2xl p-6">

        <div className="flex flex-wrap items-center justify-between gap-2 mb-5">
          <h2 className="text-xl font-bold text-[#084D36]">
            RFID Scan History
          </h2>

          <div className="flex items-center gap-2 text-xs text-gray-500">
            <RefreshCw className="w-4 h-4" />
            Refreshes every 3 seconds
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">

            <thead className="bg-[#F8FAF7] text-gray-600">
              <tr>
                <th className="p-3">Device</th>
                <th className="p-3">RFID UID</th>
                <th className="p-3">Scanner</th>
                <th className="p-3">Location</th>
                <th className="p-3">Scan Time (IST)</th>
                <th className="p-3">Status</th>
              </tr>
            </thead>

            <tbody>
              {scans.map((scan) => (
                <tr
                  key={scan.id}
                  className="border-b border-gray-100 hover:bg-gray-50"
                >
                  <td className="p-3 font-semibold">
                    {scan.tag.deviceName}
                  </td>

                  <td className="p-3 font-mono">
                    {scan.tag.uid}
                  </td>

                  <td className="p-3">
                    {scan.scannerId}
                  </td>

                  <td className="p-3">
                    {scan.location}
                  </td>

                  <td className="p-3 whitespace-nowrap">
                    {formatDate(scan.scannedAt)}
                  </td>

                  <td className="p-3">
                    <span className="bg-green-100 text-green-700 px-3 py-1 rounded-full text-xs font-semibold">
                      Recorded
                    </span>
                  </td>
                </tr>
              ))}

              {!loading && scans.length === 0 && (
                <tr>
                  <td colSpan={6} className="p-6 text-center text-gray-500">
                    {error ? 'Records unavailable' : 'No scans recorded yet'}
                  </td>
                </tr>
              )}
            </tbody>

          </table>
        </div>

        <p className="text-xs text-gray-400 mt-4">
          Showing up to 50 recent scans.
          {lastUpdated && ` Last updated: ${lastUpdated} IST`}
        </p>

      </div>

    </div>
  );
};
