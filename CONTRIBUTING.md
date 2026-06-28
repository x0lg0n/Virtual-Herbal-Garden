# Contributing to 3D HerbVision

Thank you for your interest in contributing! This project was built as a B.Tech
final-year research project, and we welcome improvements to the detection pipeline,
3D reconstruction, backend API, and viewer.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How to Contribute](#how-to-contribute)
  - [Report Bugs](#report-bugs)
  - [Suggest Features](#suggest-features)
  - [Submit a PR](#submit-a-pr)
- [Development Setup](#development-setup)
- [Style Guidelines](#style-guidelines)
- [Issues & Labels](#issues--labels)

## Code of Conduct

Please review and follow our [Code of Conduct](CODE_OF_CONDUCT.md) in all
interactions within the project.

## Getting Started

1. **Fork** this repository and clone your fork:

   ```bash
   git clone https://github.com/<your-username>/Virtual-Herbal-Garden.git
   cd Virtual-Herbal-Garden
   ```

2. Create a virtual environment and install dependencies:

   ```bash
   python -m venv venv
   venv\Scripts\activate   # Windows
   pip install -r requirements.txt
   ```

3. Set up an upstream remote:

   ```bash
   git remote add upstream https://github.com/x0lg0n/Virtual-Herbal-Garden.git
   ```

## How to Contribute

### Report Bugs

Open an [issue](https://github.com/x0lg0n/Virtual-Herbal-Garden/issues) and include:

- A clear, descriptive title.
- Steps to reproduce.
- Expected vs. actual behavior.
- Your environment (OS, Python version, installed packages).
- Relevant logs or screenshots.

### Suggest Features

Open an issue with a **Feature** label describing:

- The problem you are trying to solve.
- The proposed change and why it helps.
- Rough implementation notes (optional).

### Submit a PR

1. Create a branch from `main`:

   ```bash
   git checkout -b feature/amazing-feature
   ```

2. Make your changes, following the [style guidelines](#running-style-guidelines).
3. Add or update tests for your change.
4. Run the tests locally:

   ```bash
   python -m pytest tests/ -v
   ```

5. Commit with a clear message:

   ```bash
   git commit -m "feat: add amazing feature"
   ```

6. Push and open a PR against `main`.

## Development Setup

CPU-only is the default expectation for this project.

```bash
# Install dependencies (CPU-only, no CUDA)
pip install -r requirements.txt

# Run the backend
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

# Run the tests
python -m pytest tests/ -v
```

## Style Guidelines

- Python 3.10+, `pathlib` for all paths, `argparse` for all CLIs.
- Use `logging`, not `print`, in library code.
- Add a docstring to every public function/module.
- Keep contributions to CPU-only — no CUDA-only dependencies.

## Issues / Labels

- `bug` — something is broken
- `enhancement` — new feature or improvement
- `dependencies` — requirements bump
- `documentation` — docs improvements
- `good-first-issue` — beginner-friendly

## LICENSE

By contributing you agree that your contributions are licensed under the
[MIT License](LICENSE).

---

<div align="center">

**🌿 Thank you for contributing to 3D HerbVision! 🌿**

</div>