# KociembaLab
Graphite + Amber research workspace for comparative 3×3 Rubik's Cube search algorithms.

## Features
- Interactive Three.js cube, 18 HTM moves, undo/redo, color editing and animated verified solutions.
- Guided six-face camera and image scanning with center calibration, corrections and physical solvability validation.
- BFS, IDDFS, bidirectional BFS, IDA* and native Kociemba two-phase search.
- Four projected pattern databases, canonical move pruning, bounded search traces and coordinate inspector.
- Sequential isolated benchmarks, seeded stress tests (up to 100 trials per depth), measured worker peak RSS, CSV export, WebSocket job progress and SQLite history.
- Algorithm academy, smart solver recommendation, measured-time race replay and reconstructed subgroup replay.

## Development
Python 3.12 and Node 22 recommended. Open two terminals:
```sh
cd backend
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```
```sh
cd frontend
npm install
npm run dev
```
Visit http://localhost:5173. API documentation: http://localhost:8000/docs.

## Production
```sh
docker build -t kociembalab .
docker run --rm -p 8000:8000 -v kociemba-data:/data kociembalab
```
Visit http://localhost:8000. Railway can build the root Dockerfile using railway.toml. Mount a persistent volume at /data. Use HTTPS for camera access outside localhost. Run one server worker because the benchmark queue is process-local.

## Tests
Backend: `cd backend && python -m pytest -q`.
Frontend: `cd frontend && npm install && npm test && npm run build`.
Browser: start the app, run `npx playwright install chromium` inside frontend, then `npm run test:e2e`. Set E2E_URL for alternative deployment origins.
GitHub Actions runs backend, frontend, Docker Compose and production browser checks.

## Algorithms and methodology
| Algorithm | Approach | Optimality if solved |
|---|---|---|
| BFS | FIFO breadth layers | Yes |
| IDDFS | Increasing depth-limited DFS | Yes |
| Bidirectional BFS | Meet in the middle | Yes |
| IDA* | Admissible f=g+h thresholds | Yes |
| Kociemba | Native two-phase solver | Not guaranteed |

For branching factor b and solution depth d, BFS uses O(b^d) time and storage; IDDFS uses O(b^d) time and O(d) search stack; balanced bidirectional BFS ideally uses O(b^(d/2)) time and storage. IDA* search complexity depends on its heuristic and its stack excludes pattern-table storage.

Scramble length is not exact optimal distance. Use the same input and limits across algorithms. Search timers exclude pattern warmup; wall times include process startup. Peak RSS includes interpreter and tables. Unavailable native metrics are null. Native internal phase events are not exposed; the phase replay reconstructs observed subgroup membership from solution moves. Race playback uses measured sequential completion times. Search graph is a bounded sample, not a complete tree. The scanner assumes a centered, aligned face and requires manual review under poor lighting. Color confidence is relative, not a calibrated probability.

## API
GET /api/health, /api/cube, /api/scramble, /api/algorithms
POST /api/validate, /api/turn, /api/solve, /api/analyze, /api/phase-replay
POST /api/benchmarks/compare, /api/benchmarks/stress
GET /api/benchmarks, /api/benchmarks/{id}, /api/benchmarks/{id}/csv
POST /api/benchmarks/{id}/cancel
WS /api/benchmarks/{id}/stream

## Team allocation
1. Cube engine, geometry and validation.
2. BFS, IDDFS, bidirectional BFS and instrumentation.
3. IDA*, heuristics, pattern databases and native two-phase integration.
4. Three.js, scanner, research UI and benchmarking.

## Deployment notes
This is an academic research application. Public hosting should enforce platform-level resource/rate limits. Physical camera accuracy needs real-device validation; CI build success alone is insufficient.
