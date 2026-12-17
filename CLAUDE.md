# Notes for automated maintenance

- One small, focused change per PR, always opened as a draft. Never merge.
- Work from the first unchecked item in ROADMAP.md, or a labelled open issue.
- Every change needs tests; run `pytest` before pushing.
- Cite a source (datasheet, paper) for any physical constant or cell value. Never invent one.
- Keep the public API in `__init__.py` backward compatible; note breaking changes in the PR.
