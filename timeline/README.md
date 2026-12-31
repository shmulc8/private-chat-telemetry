# Private chat timelines

[The paired timing figure](private-turns.svg) uses only the eight prospective performance records and the separate browser click log. The products have separate panels. Each row shows the click marker, the estimated send calculated from the performance record, and the report timestamp. The row label includes the redacted conversation ID so the grouping rule is visible. Run `python3 -B timing_figure.py` here to regenerate it. The [validation table](../docs/interleaved.md#eight-fresh-private-turns) gives the exact values and compares estimates with the automation clock.

The timer milestones differ by product. ChatGPT reports the full turn. Claude reports time to first token. The chart does not treat those endpoints as equivalent. The aliases A and B are local to each panel. Triangles sit above the bars because each gap is smaller than one pixel at this scale. The table gives the exact gaps to a tenth of a millisecond.

## Original matched-run timeline

This is a standalone, offline exhibit for the eight matched synthetic sends and seven idle or unsent-draft controls. It combines the redacted summaries under `../evidence/matched/` and embeds only the resulting aggregate values in `index.html`.

Run the generator from this directory with Python 3.

```sh
python3 -B build.py
```

The generator validates trial count, mode labels, submission ordering, response ordering and the cross-stream equality checks used by the exhibit. It writes `index.html` and makes no network requests. The page has no external assets or script imports and can be opened directly from disk.

The green bar on ChatGPT is an inferred input-to-Send window from a duration field. Claude's input start was not observed. The red marker is the recorded submission event, and the blue interval shows product-specific response milestones. A successful HTTP response does not establish retention, forwarding or access to message contents.
