# 🧩 KociembaLab

**An interactive Rubik's Cube solving, visualization and algorithm benchmarking platform powered by C++20.**

[![CI](https://github.com/mad-codes7/KociembaLab/actions/workflows/ci.yml/badge.svg)](https://github.com/mad-codes7/KociembaLab/actions/workflows/ci.yml)
![C++20](https://img.shields.io/badge/C%2B%2B-20-00599C?logo=cplusplus)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)
![Docker](https://img.shields.io/badge/Docker-containerized-2496ED?logo=docker)

[**Launch KociembaLab**](https://kociembalab.onrender.com) · [API documentation](https://kociembalab.onrender.com/docs) · [API health](https://kociembalab.onrender.com/api/health)

## Overview

KociembaLab brings classical graph search, heuristic search and Kociemba's two-phase algorithm into a unified interactive research environment. It combines native search execution, 3D cube manipulation, camera-based state acquisition and reproducible performance experiments.

Solutions and benchmark measurements are computed from actual cube states rather than hardcoded results. Every successful solution is independently replayed to verify that the cube reaches its solved configuration.

## ✨ Features

| Workspace | Capabilities |
| --- | --- |
| Cube Studio | Interactive 3D cube, 18 HTM moves, scrambling, undo/redo, sticker editing and animated solution playback |
| Algorithm Lab | Configurable search algorithms, execution limits and measured search statistics |
| Comparison Arena | Compare algorithms on identical cube states and replay measured completion times |
| Benchmark Center | Seeded stress experiments, statistical summaries, CSV export, job history and WebSocket progress |
| Camera Scanner | Guided six-face scanning, center-color calibration, manual correction and solvability validation |
| Advanced Research | Compact coordinates, heuristic bounds, sampled search graphs and two-phase analysis |
| Algorithm Academy | Explanations of search strategies and algorithm behavior |
| Settings | Playback and workspace preferences |

## 🏗️ Architecture

```mermaid
flowchart TD
    UI["React / TypeScript / Three.js"] -->|"REST / WebSocket"| API["FastAPI"]
    API -->|"pybind11"| CPP["Native C++20 Engine"]
    CPP --> Cube["Cube geometry and coordinates"]
    CPP --> Search["BFS / IDDFS / Bidirectional BFS / IDA*"]
    CPP --> K["Kociemba Two-Phase"]
    Search --> PDB["Pattern databases"]
    K --> Tables["Coordinate pruning tables"]
    API --> Jobs["Benchmark orchestration"]
    Jobs --> Workers["Isolated solver workers"]
    Workers --> CPP
    Jobs --> DB["SQLite history"]
```

C++20 is the production computation layer. FastAPI provides HTTP endpoints, WebSocket communication, job scheduling, result serialization and persistence. The Python interface requires the compiled native extension and does not automatically fall back to Python solvers. Native search calls release the Python GIL.

## 🧠 Search algorithms

All solvers use the half-turn metric (HTM), where a quarter turn, inverse turn or half turn counts as one move.

| Algorithm | Approach | Optimality when solved |
| --- | --- | --- |
| Breadth-First Search (BFS) | FIFO breadth layers with visited-state tracking | Optimal |
| Iterative Deepening DFS (IDDFS) | Increasing depth-limited searches | Optimal |
| Bidirectional BFS | Meet-in-the-middle search | Optimal |
| Iterative Deepening A* (IDA*) | Admissible cost thresholds, f = g + h | Optimal |
| Kociemba Two-Phase | Coordinate-guided subgroup and restricted-move searches | Not guaranteed |

For effective branching factor b and solution depth d, BFS has O(b^d) time and storage complexity. IDDFS uses O(b^d) time with a depth-linear search stack for fixed branching. Balanced bidirectional BFS ideally uses O(b^(d/2)) time and storage. IDA* performance depends on heuristic quality; its search stack excludes pattern-table storage. These are theoretical models, not runtime guarantees.

### Pattern databases

IDA* uses four abstract-state distance tables generated through BFS from solved projections.

| Projection | Reachable entries |
| --- | ---: |
| Corners 0, 1, 2 | 9,072 |
| Corners 4, 5, 6 | 9,072 |
| Edges 0, 1, 2 | 10,560 |
| Edges 8, 9, 10 | 10,560 |
| **Total** | **39,264** |

The heuristic combines these distances and a misplaced-cubie lower bound using their maximum to preserve admissibility.

### Kociemba Two-Phase

The native solver uses coordinate transition tables and paired pruning databases:

1. **Subgroup reduction:** corner orientation (2,187 values), edge orientation (2,048 values), and middle-slice membership (495 values).
2. **Restricted search:** corner and non-slice edge permutations (40,320 values each), plus middle-slice permutation (24 values).

The restricted move set is U, U2, U', D, D2, D', R2, L2, F2 and B2. The solver records its actual phase boundary, verifies the returned sequence and reports search statistics.

## Cube representation

The external representation is a 54-character facelet string in URFDLB order. The native search engine uses a compact 40-byte cubie representation.

| Coordinate field | Storage |
| --- | ---: |
| Corner permutation | 8 bytes |
| Corner orientation | 8 bytes |
| Edge permutation | 12 bytes |
| Edge orientation | 12 bytes |

Physical solvability checks include sticker counts, fixed centers, cubie identity and uniqueness, corner twist modulo three, edge flip modulo two and matching permutation parity.

The move vocabulary contains all 18 HTM moves. Depth-first searches support canonical move pruning, while graph searches track visited states.

## 📊 Benchmarking

Algorithms are evaluated on shared cube states with matching resource limits. Seeded stress tests support up to 100 trials per scramble length, subject to the job-size limit. Each trial runs in an isolated process.

| Metric | Description |
| --- | --- |
| Search time | Native computation time excluding table initialization |
| Wall time | Worker startup, initialization, search and result delivery |
| Generated nodes | Native generated-state counter |
| Expanded nodes | Native expansion counter |
| Solution length | Verified number of HTM moves |
| Peak search states | Maximum tracked search storage count |
| Estimated memory | Approximate search storage |
| Peak RSS | Native OS process high-water mark, including interpreter and tables |
| Success rate | Verified solutions divided by attempted trials |

Benchmarks support CSV export, progress streaming and cooperative cancellation between trials. Summary averages and maxima use verified solutions; unsuccessful trials remain visible in the raw results.

## 🛠️ Technology stack

| Layer | Technologies |
| --- | --- |
| Core engine | C++20, standard library |
| Native bindings | pybind11, CMake |
| API | Python 3.12, FastAPI, Uvicorn, WebSockets |
| Frontend | React, TypeScript, Vite |
| Visualization | Three.js, WebGL |
| Scanner | MediaDevices, Canvas, center-color calibration |
| Storage | SQLite |
| Testing | CTest, Pytest, Vitest, Playwright |
| Infrastructure | Docker, Docker Compose, GitHub Actions, Render |

## Repository structure

```text
KociembaLab/
├── backend/
│   ├── native/
│   │   ├── cube.hpp
│   │   ├── search.hpp
│   │   ├── bindings.cpp
│   │   ├── cube_test.cpp
│   │   └── CMakeLists.txt
│   ├── native_api.py
│   ├── main.py
│   ├── benchmarks.py
│   ├── benchmark_api.py
│   ├── test_*.py
│   └── Dockerfile
├── frontend/
│   ├── src/
│   ├── e2e/
│   └── Dockerfile
├── .github/workflows/ci.yml
├── compose.yaml
├── Dockerfile
└── README.md
```

The backend also retains Python reference implementations of cube geometry, coordinates, heuristics and search for independent differential testing.

## 🚀 Getting started

### Docker (recommended)

Install Git and Docker.

```bash
git clone https://github.com/mad-codes7/KociembaLab.git
cd KociembaLab
docker build -t kociembalab .
docker run --rm -p 8000:8000 -v kociemba-data:/data kociembalab
```

Open http://localhost:8000. Interactive API documentation is available at http://localhost:8000/docs.

For separate development containers:

```bash
docker compose up --build
```

Open http://localhost:5173.

### Native development

Requires Python 3.12, Node.js 22, CMake 3.18+ and a C++20-capable compiler. Commands below target Linux, macOS or WSL.

**Backend**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt pybind11==2.13.6
cmake -S native -B native/build -DCMAKE_BUILD_TYPE=Release -Dpybind11_DIR="$(python -m pybind11 --cmakedir)" -DCMAKE_LIBRARY_OUTPUT_DIRECTORY="$PWD"
cmake --build native/build --parallel 2
ctest --test-dir native/build --output-on-failure
python -m uvicorn main:app --reload --port 8000
```

**Frontend — separate terminal**

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The Vite development proxy forwards requests to FastAPI.

## 🔌 API reference

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | /api/health | Health and native engine identification |
| GET | /api/cube | Solved state and supported moves |
| GET | /api/scramble | Seeded scramble generation |
| GET | /api/algorithms | Available solver algorithms |
| POST | /api/validate | State and solvability validation |
| POST | /api/turn | Apply a move sequence |
| POST | /api/solve | Execute a native search |
| POST | /api/analyze | Coordinates and heuristic bounds |
| POST | /api/phase-replay | Reconstruct subgroup membership |
| POST | /api/benchmarks/compare | Submit comparison |
| POST | /api/benchmarks/stress | Submit stress experiment |
| GET | /api/benchmarks | Benchmark history |
| GET | /api/benchmarks/{id} | Job status and results |
| POST | /api/benchmarks/{id}/cancel | Cancel job |
| GET | /api/benchmarks/{id}/csv | Download CSV |
| WS | /api/benchmarks/{id}/stream | Stream job progress |

Algorithm IDs: bfs, iddfs, bidirectional, ida_star, kociemba.

Example health request:

```bash
curl https://kociembalab.onrender.com/api/health
```

Example solver request:

```bash
curl -X POST https://kociembalab.onrender.com/api/solve \
  -H 'Content-Type: application/json' \
  -d '{"state":"UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB","algorithm":"kociemba","seconds":5,"nodes":1000000,"depth":24}'
```

See the [OpenAPI documentation](https://kociembalab.onrender.com/docs) for request schemas and response details.

## ✅ Testing

After building the native extension as described above:

```bash
cd backend
ctest --test-dir native/build --output-on-failure
python -m pytest -q
```

Frontend tests:

```bash
cd frontend
npm install
npm test
npm run build
```

Browser tests, with the application running:

```bash
cd frontend
npx playwright install chromium
npm run test:e2e
```

Set E2E_URL to target a different origin. GitHub Actions runs native compilation, backend tests, frontend tests, Docker Compose checks and production browser tests. Differential tests compare native output with reference implementations; deep-scramble tests validate two-phase solutions and subgroup boundaries.

## ☁️ Deployment

The application is hosted on Render as a Docker web service, using the root Dockerfile and main branch. The container builds the frontend and native extension, then serves both the frontend and API through a single Uvicorn process.

| Setting | Value |
| --- | --- |
| Runtime | Docker |
| Dockerfile | ./Dockerfile |
| Build context | Repository root |
| Health endpoint | /api/health |
| PORT | Assigned by hosting platform |
| KOCIEMBA_WEB_DIR | /app/web |
| KOCIEMBA_BENCHMARK_DB | /data/history.sqlite3 |

Use one API worker because the benchmark queue is process-local. A persistent volume at /data is required for durable benchmark history. Render's free service can sleep when idle and uses ephemeral local storage.

## Research and operational notes

- Scramble length is not equivalent to optimal solution depth.
- Time, node, depth and estimated-memory budgets can terminate searches before a solution is found.
- Search-memory estimates are not hard RSS limits; table initialization and process overhead contribute to actual memory consumption.
- Search graphs contain bounded samples; race playback represents measured sequential runs, not simultaneous competition.
- Camera scanning requires HTTPS outside localhost, appropriate lighting and manual verification. Real-device accuracy is not guaranteed by automated tests.
- Public production hosting should enforce resource and request-rate limits.

---

**KociembaLab** — Explore the cube. Understand the search. Measure the difference.
