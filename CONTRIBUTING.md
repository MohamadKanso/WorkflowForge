# Contributing

Thank you for taking a look at WorkflowForge.

This project is designed to be beginner-friendly while still being useful for real
workflow and AI operations work.

Good first contributions include:

- adding new workflow friction rules
- improving the public demo
- adding example operational documents
- improving tests
- adding clearer explanations to the docs

## Local setup

```bash
git clone https://github.com/MohamadKanso/WorkflowForge
cd WorkflowForge
python3 -m pip install -e ".[dev]"
python3 -m pytest
```

## Contribution style

- Use UK English in user-facing text.
- Keep explanations plain and practical.
- Use fake examples only.
- Avoid adding dependencies unless they clearly improve the project.
- Add or update tests when changing the engine.

