# Demo2 – 3-Node Power System Conceptual Design (v0.1)

## 1. Problem statement (What & Why)

This document describes a **minimal 3-node power system model (A–B–C)** that connects:

> spatial siting results from Demo1 → node-level resource quality → simple system-level behaviour.

The goal of Demo2 v0.1 is **conceptual**, not computational:

- Define a tiny network (3 nodes, 3 lines) that is easy to understand and draw.
- Specify what exists at each node (load, baseline generation, RES potential).
- Show how **Demo1 suitability scores** can be mapped into **node resource quality factors**.
- Outline the basic constraints and objective (e.g. minimise unmet load) without yet implementing a full optimisation or PyPSA model.

This version is intended as a **design and communication artefact** (for README, PI, reviewers).  
Later versions can translate this design into actual code and optimisation.

---

## 2. Network topology (A–B–C system)

We consider a small abstract grid with three aggregated zones:

- **Node A** – high-quality renewable resource area (e.g. best siting scores), moderate load.
- **Node B** – medium resource quality, acts as a “central” node or hub, largest load.
- **Node C** – lower resource quality, smaller load, possibly more peripheral.

The transmission network is:

- Line 1: **A ↔ B**
- Line 2: **B ↔ C**
- Line 3: **A ↔ C**

For v0.1:

- All lines are treated as **DC lines** with:
  - a linearised power flow relation,
  - a **thermal capacity limit** (|flow| ≤ F_max),
  - no losses (for simplicity).
- Power flows are sign-convention based (e.g. positive from the first node to the second).

The exact numerical parameters (reactances, capacities) will be defined in a later step.  
For now, we only care that each line has a **finite capacity** and connects the three nodes into a meshed triangle.

---

## 3. Node components (what lives at each node)

Each node can host a small set of components:

- **Load \( L_n(t) \)**  
  - Time-varying or representative single-period demand.
  - Node B typically has the largest load; A and C have smaller loads.

- **Baseline / dispatchable generation \( G^{\text{base}}_n(t) \)**  
  - Represents existing conventional generation (e.g. gas, imports).
  - Optional at each node; we can start with baseline only at one node (e.g. B).

- **Variable renewable generation \( G^{\text{RES}}_n(t) \)**  
  - Represents wind/solar potential derived from Demo1.
  - Its maximum usable potential is scaled by a **resource quality factor** from siting.

- **Unserved energy / load shedding \( U_n(t) \)**  
  - Non-negative variable representing unmet load.
  - Penalised heavily in the objective (minimise total unmet load).

A simple nodal power balance (conceptual) is:

> generation (baseline + RES)  
> + net imports (line inflows − outflows)  
> − load  
> − unmet load  
> = 0   at each node, in each time step.

We do **not** need to implement this equation yet; for v0.1 it is enough to state that:

- Every node enforces a power balance constraint.
- Transmission flows are consistent with DC line equations and capacity limits.

---

## 4. Link to Demo1 (Siting → Node resource quality)

Demo1 produced **spatial suitability maps** for renewable siting (e.g. solar / wind), including:

- DEM / irradiance preprocessing,
- land-use and protection constraints,
- distance to infrastructure,
- a final **suitability score** per raster cell and a binary feasibility mask.

To connect Demo1 to Demo2, we:

1. **Aggregate spatial cells into three zones (A, B, C)**  
   - Each node represents one aggregated area (cluster of cells or region).
   - For each zone, we collect the suitability scores of all feasible cells.

2. **Compute a node-level resource index**  
   - For each node n ∈ {A, B, C}, compute e.g.:
     - mean, median, or high-percentile suitability of its feasible cells,
   - Normalise this index to a **resource quality factor**:
     - \( \alpha_n ∈ [0, 1] \) (1 = best resource, 0 = worst).

3. **Map resource quality to RES potential**  
   - Define node-level installable caps \( \overline{G}^{\text{RES}}_n \) (can differ by node).
   - Effective RES dispatch cap becomes:
     - \( \overline{G}^{\text{RES,eff}}_n = \alpha_n \cdot \overline{G}^{\text{RES}}_n \)
   - Intuition:
     - Node A (high suitability) → large usable RES potential.
     - Node C (low suitability) → small RES potential.

At this stage, Demo2 does **not** need the full spatial detail.  
It only needs **three numbers \( \alpha_A, \alpha_B, \alpha_C \)** that encode Demo1’s siting information in a compact way.

---

## 5. Minimal mathematical formulation (v0.1)

Let \( n \in \{A, B, C\} \) and \( \ell \in \{A\!\!-\!B, B\!\!-\!C, A\!\!-\!C\} \). Single time slice; add index \( t \) if using multiple slices.

**Parameters**
- \( L_n \): load at node \( n \) (YAML: `nodes.*.load`).
- \( \alpha_n \in [0, 1] \): resource quality / derate factor at node \( n \) (YAML: `nodes.*.alpha`).
- \( \overline{G}^{\text{RES}}_n \): node-level RES installable cap before derate (YAML: `nodes.*.res_cap`).
- \( \overline{G}^{\text{base}}_n \): baseline gen cap (YAML: `nodes.*.base_gen_max`, can be 0).
- \( F^{\max}_\ell \): line thermal limit (YAML: `lines.*.f_max`).
- \( x_\ell \): line reactance (use \( b_\ell = 1/x_\ell \) if preferred; YAML: `lines.*.x`).
- \( \lambda \): penalty coefficient for unmet load (YAML: `globals.penalty_unserved`, large number).

**Toy numeric example (from `configs/demo2_toy.yml`)**
- Nodes:
  - A: load=10, res_cap=25, alpha=0.9 (res_derated=22.5), base_gen_max=0
  - B: load=20, res_cap=18, alpha=0.6 (res_derated=10.8), base_gen_max=15
  - C: load=8, res_cap=12, alpha=0.3 (res_derated=3.6), base_gen_max=0
- Lines:
  - A-B: f_max=15, x=0.1
  - B-C: f_max=15, x=0.1
  - A-C: f_max=10, x=0.2
- Time slice: t1 (weight=1.0)

**Decision variables**
- \( g^{\text{RES}}_n \ge 0 \): RES dispatch.
- \( g^{\text{base}}_n \ge 0 \): baseline dispatch.
- \( f_\ell \): flow on line \( \ell \) (signed, from first to second node).
- \( \theta_n \): voltage angle at node \( n \) (relative).
- \( U_n \ge 0 \): unmet load.

**Constraints**
- RES cap: \( 0 \le g^{\text{RES}}_n \le \alpha_n \, \overline{G}^{\text{RES}}_n \).
- Baseline cap: \( 0 \le g^{\text{base}}_n \le \overline{G}^{\text{base}}_n \).
- Power balance (per node):  
  \( g^{\text{base}}_n + g^{\text{RES}}_n + \sum_{\ell \in \text{in}(n)} f_\ell - \sum_{\ell \in \text{out}(n)} f_\ell - L_n - U_n = 0 \).
  - Oversupply is naturally avoided by the RES/baseline caps; no explicit curtailment variable in v0.
- DC flow: for each line \( \ell = i\!-\!j \), \( f_\ell = (\theta_i - \theta_j)/x_\ell \).
- Line limits: \( -F^{\max}_\ell \le f_\ell \le F^{\max}_\ell \).
- Angle reference: fix one node (e.g., set \( \theta_A = 0 \)) to anchor angles and keep flows unique.

**Objective**
- Minimise total unmet load:  
  \( \min \sum_n \lambda \, U_n \)  
  Optional extras: add baseline cost \( c^{\text{base}}_n g^{\text{base}}_n \) if modeling fuel costs later.

**How to read/use this**
- The only “expensive” thing is \( U_n \), so the solver tries to serve load within line limits and RES/baseline caps.
- Allowing \( g^{\text{RES}}_n \) to vary up to its cap already handles oversupply (no explicit curtailment variable). Node RES caps are static “installable” limits; alpha scales them by resource quality.
- With multiple time slices, add index \( t \) to \( L, g, f, U \) and weight each slice in the objective by its duration/weight.

---

## 6. Minimal v0 implementation choices (practical)
- **Time handling**: single time slice (`time_slices[0]` in YAML) to validate the balance/flow structure.
- **Inputs**: YAML-only parameters for v0; keep names aligned with `configs/demo2_toy.yml` (node-level `res_cap` + `alpha` for derate, no global RES baseline).
- **Engine**: pure Python script skeleton (no external solver yet) to wire data → constraints.
- **Objective**: only unmet-load penalty; add other cost terms later once the flow is stable.
- **Angle anchor**: set \( \theta_A = 0 \) by convention to make DC flows unique.
- **Forward DC sanity**: compute \( \theta \) and \( f \) from a toy net injection using `dc_flow.solve_theta_from_injection`, then print `theta/flow` via `python src/demo2_model.py --forward-dc`.

---

## 7. Next steps and planned extensions

This v0.1 document deliberately stops at the conceptual level.  
Future steps:

1. **Add explicit equations and symbols**
   - Formalise nodal power balance and DC line-flow equations.
   - Write a compact mathematical model (variables, parameters, constraints, objective).

2. **Choose representative numerical parameters**
   - Define loads at A/B/C and line capacities.
   - Pick simple time series or 1–3 representative time slices.

3. **Prototype implementation**
   - Implement the model in Python (custom scripts) or PyPSA-based network.
   - Use the aggregated resource factors \( \alpha_n \) as inputs from Demo1.

4. **Link back to documentation & visualisation**
   - Add a simple topology figure (3-node triangle).
   - Show how changing \( \alpha_n \) (from different siting assumptions) affects:
     - RES utilisation,
     - unmet load,
     - congestion on lines.

The purpose of this design is to provide a **clean, transparent bridge** between:

> spatial siting demo (Demo1) → simplified system behaviour (Demo2),

so that reviewers and potential supervisors can see **how your geospatial work naturally extends into system modelling**.
