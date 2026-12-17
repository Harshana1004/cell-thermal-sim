# Roadmap

The weekly maintenance run takes the first unchecked item, does it in one small
draft PR, and ticks it in that PR. Keep each item reviewable in under 15 minutes.

- [ ] Add a datasheet link and test date for every built-in cell
- [ ] Add Samsung 50S, LG M50LT and Sony/Murata VTC6A 21700 cells
- [ ] Add 18650 geometry presets (side and end areas)
- [ ] Vectorise `simulate` over several packs at once
- [ ] Add `simulate` support for a constant-current constant-voltage (CC-CV) charge
- [ ] Add a Matplotlib heat-map helper for `Result.final_T` (optional dependency)
- [ ] Add a semi-implicit solver for large time steps
- [ ] Add a temperature-dependent resistance option
- [ ] Add a validation notebook against a published cell-heating dataset
- [ ] Publish docs with MkDocs on GitHub Pages
- [ ] Add a release workflow that publishes to PyPI on a tag
