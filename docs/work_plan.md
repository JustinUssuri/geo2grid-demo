# Work Plan – Demo2 (3-Node Power System)

> This file is the **single source of truth** for day-to-day progress on Demo2.  
> Keep it simple, keep it honest, keep it updated.

---

## 0. Conventions

- Use **checkboxes** for tasks:
  - `[ ]` not started
  - `[-]` in progress / partially done
  - `[x]` finished
- Codex / automation can:
  - append new daily sections under **Section 4 – Daily Log**,
  - update checkboxes for existing tasks.
- This file is for **reality tracking**, not for presentation.

---

## 1. High-level Milestones (Demo2)

### M1 – Conceptual Design (3-node model)

Goal: Have a clean conceptual model for a 3-node A–B–C power system that can later be implemented.

- [x] Define purpose and scope of Demo2 (concept note)
- [x] Define 3-node topology (A–B–C + 3 lines)
- [x] Define node components (load, baseline gen, RES, unmet load)
- [x] Define mapping: external siting results → node resource quality factors (α_A, α_B, α_C)
- [x] Create `demo2_design.md` with v0.1 conceptual model
- [x] Add simple mathematical formulation (variables / constraints / objective)
- [x] Add rough numeric example (toy numbers for loads, capacities)
- [x] Decide implementation path: custom Python vs PyPSA

---

### M2 – Minimal Implementation (v0.1)

Goal: A tiny but running model (or script) that reflects the conceptual design.

- [ ] Implement 3-node + 3-line network in code (Python or PyPSA)
- [x] Define a small input file for node loads and line capacities (e.g. CSV or YAML)
- [ ] Read node-level resource factors α_n from a simple config
- [ ] Run a tiny scenario (single time step or 2–3 representative time slices)
- [ ] Produce 1–2 simple result plots / tables
- [ ] Short README for Demo2 explaining:
  - what the model does,
  - what the inputs are,
  - how resource factors change system behaviour

---

### M3 – Extensions & Applications

Goal: Make Demo2 useful as a **storytelling and application** tool.

- [ ] Add a simple sensitivity study (e.g. change α_A / α_B / α_C and re-run)
- [ ] Add a small “results” section in the README (few bullet points + one figure)
- [ ] Prepare a short paragraph describing Demo2 for emails / applications
- [ ] Integrate Demo2 into a personal “portfolio” list (for PIs, RA/PhD, industry)
- [ ] (Optional) Explore linking this repo to the siting demo repo via a simple data interface

---

## 2. Active Focus (This Week)

> This section should contain **at most 3–5 active tasks**.  
> When something is done, move it to the relevant milestone section and replace it with a new small task.

- [x] Flesh out `build_model` with incidence/balance placeholders and a simple self-check print (no solver yet).
- [x] Add a lightweight CLI/run mode to print parsed caps/loads/alphas for sanity checks.
- [x] Draft a short README/notes snippet on env setup (`conda env create -f environment.yml`) and running tests (`pytest tests/test_params.py`).
- [x] Add a rough numeric example (toy numbers for loads, capacities) to `docs/design.md`.
- [x] Produce a tiny scenario summary table (e.g., forward DC outputs) under `results/`.

---

## 3. Templates for Codex / Automation

These are templates Codex can copy-paste when creating new entries.

### 3.1 New task template

```md
- [ ] TASK: <short actionable description>
  - CONTEXT: <why this matters / which milestone>
```

---

## 4. Daily Log

### 2025-12-21
- [x] Added a toy numeric example to `docs/design.md` and a forward DC demo table under `results/`.

### 2025-12-14
- [x] Rebuilt YAML parsing with pydantic models (globals/nodes/lines/time_slices), keeping the dict interface stable for `demo2_model.py`.
- [x] Added `environment.yml` (conda, pydantic, PyYAML, pytest) and a pytest smoke test (`tests/test_params.py`) covering valid config and bad line endpoints; fixed imports for tests.
- [x] Confirmed pytest smoke run passes after updating env.

### 2025-12-13
- [x] Agreed on a minimal v0 route (single slice, YAML-only inputs, pure Python skeleton, unmet-load penalty objective) to validate the data-to-constraint flow before adding solver/multi-period complexity.
- [x] Updated the week’s focus to align `docs/design.md` with the toy parameters and to stub YAML loading/model structures in `src/demo2_model.py` per the v0 plan.
- [x] Switched RES caps to node-level static installable values (`nodes.*.res_cap`) with alpha derate; removed global RES baseline and reflected the change in design and scaffold notes.

### 2025-12-12
- [x] Updated Demo2 architecture diagram (`docs/architecture.mmd`) to focus on inputs, model setup (math + params), 3-node core, and outputs; removed Demo1 dependency.
- [x] Clarified concept notes (RES baseline cap rationale, DC flow intuition, handling unmet load/curtailment) to unblock newcomers.
- [x] Added project scaffold: `configs/demo2_toy.yml`, `src/demo2_model.py` placeholder, empty `data/` and `results/` with `.gitkeep`, plus `docs/structure.md`.
- [x] Drafted minimal math formulation (params, variables, constraints, objective) in `docs/design.md`; still need to align variable names with configs and code.
- Notes: math formulation, toy parameters, and implementation path choice still pending (see Active Focus).
