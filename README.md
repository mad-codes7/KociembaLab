# KociembaLab
Rubik's Cube algorithm research workspace — Graphite + Amber.

## Phase 1 foundation
Python/FastAPI backend and React/TypeScript frontend. Cube turns use the URFDLB facelet convention and geometrically generated permutations.

Run backend: `cd backend && pip install -r requirements.txt && uvicorn main:app --reload`.
Run frontend: `cd frontend && npm install && npm run dev`.
Tests: `cd backend && python -m pytest`.
Docker: `docker compose up --build`.

Phase 2: solvers and benchmarks. Phase 3: 3D studio, scanner and advanced UI. Phase 4: release verification and deployment.
