# Residential package review fixtures

`residential-r49.json` is the unmodified personal garage project at commit
`62a72ec`, revision 49. `provenance.json` records its original path and byte hash.
It retains reported field observations and unresolved questions.

`workbench.review_demo` generates independent cases from this frozen input:
clean, stale, CSV dimension error, DXF contour error, hash error and a corrected
replacement package. Every dimension mutation and reviewer decision is labeled
synthetic. The source file is never edited. General rule tests use the smaller
synthetic `../project.json` fixture through `test_cuts.rectangular_phase`.

Generated demonstration files belong in ignored `build/` or `web/public/data/`.
Original field data is not a claim that the repair or access arrangement is
approved, fitted or complete.
