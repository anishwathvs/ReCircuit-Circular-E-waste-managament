#!/bin/bash
# Repeats the backend tests of Table VIII against a LOCAL throw-away database.
# Never point DATABASE_URL at the Neon project: the script adds rows.
#   1. create an empty PostgreSQL database; in backend/: npm ci && npx prisma db push
#   2. export DATABASE_URL=postgresql://postgres@localhost:5432/eco
#      export JWT_SECRET=bench-secret RFID_API_KEY=bench-test-key PORT=5001
#   3. cd backend && bash <path>/run_tests.sh
# Two cases need a manual step: stop PostgreSQL (expect 500), and start the
# server without RFID_API_KEY (expect 401).
case "$DATABASE_URL" in *localhost*|*127.0.0.1*) ;; *) echo "DATABASE_URL must be local"; exit 1;; esac
B=http://localhost:${PORT:-5001}; U=$B/api/iot/rfid; K="x-api-key: $RFID_API_KEY"; J='Content-Type: application/json'
Q(){ psql "$DATABASE_URL" -qAtc "$1"; }
npx tsx src/index.ts > /tmp/rfid_bench.log 2>&1 & S=$!; trap 'pkill -P $S; kill $S 2>/dev/null' EXIT
for i in $(seq 30); do curl --noproxy '*' -s -o /dev/null $B/api/health && break; sleep .5; done
Q "insert into \"RfidTag\"(id,uid,\"deviceName\",\"deviceType\") values('bench-tag','408C9153','Demo Laptop','Laptop') on conflict do nothing"
c(){ n="$1"; want=$2; ev=$3; shift 3; a=$(Q 'select count(*) from "RfidScanEvent"'); s=$(curl --noproxy '*' -s -o /tmp/rfid_body -w '%{http_code}' "$@"); b=$(Q 'select count(*) from "RfidScanEvent"')
  [ "$s" = "$want" ] && [ $((b-a)) = "$ev" ] && r=match || r=DIFFERENT; printf '%-42s status %s  new events %s  %s\n' "$n" "$s" $((b-a)) $r; }
post(){ n="$1"; w=$2; e=$3; d="$4"; shift 4; c "$n" $w $e $U/scan -H "$J" -d "$d" "$@"; }
post 'Valid key, registered UID'           201 1 '{"uid":"408C9153"}' -H "$K"
post 'UID in lower case with spaces'       201 1 '{"uid":" 408c9153 "}' -H "$K"
post 'No API key'                          401 0 '{"uid":"408C9153"}'
post 'Wrong API key'                       401 0 '{"uid":"408C9153"}' -H 'x-api-key: nope'
post 'Empty JSON object'                   400 0 '{}' -H "$K"
post 'Eight characters, not hexadecimal'   400 0 '{"uid":"ZZ8C9153"}' -H "$K"
post 'Six hexadecimal characters'          400 0 '{"uid":"408C91"}' -H "$K"
post 'Unregistered 4-byte UID'             404 0 '{"uid":"DEADBEEF"}' -H "$K"
post 'Unregistered 7-byte UID'             404 0 '{"uid":"04A1B2C3D4E5F6"}' -H "$K"
post 'Malformed JSON (400 would be right)' 500 0 '{"uid":' -H "$K"
c    'History, no token'                   401 0 $U/scans
c    'History, invalid token'              403 0 $U/scans -H 'Authorization: Bearer x'
T=$(node -e "console.log(require('jsonwebtoken').sign({userId:'u',email:'bench@example.com',role:'USER',name:'bench'},process.env.JWT_SECRET,{expiresIn:'1h'}))")
c    'History, USER role (no role check)'  200 0 $U/scans -H "Authorization: Bearer $T"
post 'Spoofed scanner and location'        201 1 '{"uid":"408C9153","scannerId":"ESP32-99","location":"Other"}' -H "$K"
grep -o '"scannerId":"[^"]*","location":"[^"]*"' /tmp/rfid_body | sed 's/^/    stored as /'
echo -n '60 repeated scans: '; for i in $(seq 60); do curl --noproxy '*' -s -o /dev/null -w '%{http_code}\n' $U/scan -H "$K" -H "$J" -d '{"uid":"408C9153"}'; done | sort | uniq -c
echo "rows, distinct ids: $(Q 'select count(*), count(distinct id) from "RfidScanEvent"')"
curl --noproxy '*' -s $U/scans -H "Authorization: Bearer $T" | node -e "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{const a=JSON.parse(s).scans;console.log('history rows:',a.length,' newest first:',a.every((x,i)=>!i||a[i-1].scannedAt>=x.scannedAt))})"
