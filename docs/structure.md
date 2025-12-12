# Project structure (scaffold)

- `docs/` – design, work plan, guidelines, architecture diagram.
- `configs/` – small YAML/CSV inputs; start with `demo2_toy.yml`.
- `src/` – model code. Entry point placeholder: `demo2_model.py`.
- `data/` – raw or intermediate data (kept empty with `.gitkeep`).
- `results/` – run outputs (tables/plots; `.gitkeep` placeholder).

Next steps:
- Fill the math section in `docs/design.md` and align variable names with `demo2_toy.yml`.
- Implement parsing + model build in `src/demo2_model.py` (balance, DC flow, unmet load).
- Write a short README pointing to the toy config and how to run the script.
