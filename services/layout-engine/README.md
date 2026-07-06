# Layout Engine Service (M3)

Solves the newspaper page layout problem as a constraint satisfaction problem
using Google OR-Tools. Falls back to a first-fit-decreasing heuristic if the
solver times out or returns infeasible.

## Endpoints

| Method | Path                  | Description                              |
|--------|-----------------------|------------------------------------------|
| POST   | /api/v1/layout/solve  | Run full solver for a page               |
| POST   | /api/v1/layout/reflow | Partial reflow for late-breaking changes |

## Algorithm

1. **Constraint Model (OR-Tools CP-SAT)**
   - Decision vars: x, y, width, height per component (integer points)
   - Constraints: no-overlap (non-overlapping rectangles), within-trim-box,
     ad positions fixed, column alignment, gutter spacing
   - Objective: minimize whitespace + maintain editorial priority order

2. **Fallback Heuristic (First-Fit Decreasing)**
   - Sort components by area (desc)
   - Place each in the first available slot (top-to-bottom, left-to-right)
   - Guaranteed to produce a layout in <100ms

## Performance Targets

- Single page solve: <5 seconds (P95)
- Fallback reflow: <100ms (P99)
