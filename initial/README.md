# Campus Lab Equipment Reservation — initial workspace

A standalone sample with fictional data. Three independently launched services: Gateway receives all public /api requests; booking aggregates availability using catalog and a local H2 database; catalog owns the equipment definitions. The Vue UI uses same-origin /api requests.

## Run with Java and Node
Prerequisites: JDK 17+, Maven 3.9+, Node.js 22 and npm, curl, Bash 4.3 or newer (the runner uses associative arrays, wait -n and /dev/tcp; not macOS system Bash 3.2). On machines without Bash 4.3+, use the manual startup below.
Run from this workspace:
```sh
mvn -B package
cd frontend && npm ci --no-audit --no-fund && npm run build && cd ..
./run-local.sh
```
Open http://127.0.0.1:5173. Gateway API: http://127.0.0.1:8080. Catalog (internal) 8081, booking (internal) 8082. For custom ports: set CATALOG_PORT BOOKING_PORT GATEWAY_PORT WEB_PORT before invoking the script. The script rejects invalid, duplicate and already-listening loopback ports before launch, binds native services only to loopback, stops child processes on Ctrl+C and writes service logs in logs/; on Windows without Bash, use four PowerShell consoles: set each service's SERVER_ADDRESS to 127.0.0.1, SERVER_PORT to its port and booking's CATALOG_URL / gateway's BOOKING_URL as needed; start each jar using java -jar; from frontend set GATEWAY_URL and run node node_modules/vite/bin/vite.js preview --host 127.0.0.1 --port 5173 --strictPort. Wait until each health endpoint succeeds.

The H2 in-memory database lasts for the booking service process, not browser refresh. Stop/restart that service (or entire workspace) to reset to deterministic synthetic data. Default fixture date 2030-05-10, fixed clock window 2030-05-01 through 2030-05-31. Microscope 09:00 on May 10 is preoccupied; all other slots initially available.

## Docker Compose
Docker Engine and Compose V2 required. Clean build needs internet for dependencies and images. Use an isolated project:
```sh
docker compose -p lab-initial up --build --wait
# inspect http://127.0.0.1:5173
docker compose -p lab-initial down
```
Override GATEWAY_PORT and WEB_PORT if occupied. No persistent volume or database outside the project. To reset, use project down then up. No runtime calls to external services.

## Starting state
The existing desktop equipment/date view and GET APIs are functional. Booking API returns HTTP 501, front-end reservation submission is scaffolding only, and the desktop grid is not responsive. Implement the missing workflow using the task brief and API contract below. Do not replace real services/seed data.

## Target API (POST currently 501)
- GET /api/equipment?date=2030-05-10: {data:[{id,name,slots:[{time,available}]}]}
- GET /api/reservations?date=2030-05-10: {data:[{id,deviceId,date,slot}]}
- POST /api/reservations JSON {deviceId,date,slot}: 201 with {data:{id,deviceId,date,slot}}, 400 invalid input, 404 unknown equipment, 409 conflict. Valid date strings YYYY-MM-DD in the fixture month; catalog IDs microscope-01, oscilloscope-01, laser-01, fixed 09:00,10:00,11:00,14:00. No authentication, production data or personal information.

Dependency versions pinned in Maven parent and frontend package-lock; all project code and fixtures newly authored for this exercise. Refer to package-level source and authorization declaration for redistribution terms.
