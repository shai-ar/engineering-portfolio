# Module guide

[Engineering Portfolio](../README.md) · [Workshop catalog](../lessons/workshop/README.md) · [Engineering Intelligence Lab](https://github.com/shai-ar/engineering-intelligence-lab/blob/main/LIBRARY.md)

A module groups exercises around one engineering concern. A project can span several modules. For example, [P001 · Concurrent transactions](../lessons/001-concurrent-transactions/README.md) connects database isolation to concurrent execution. Run workshop exercise `026` to isolate the savepoint behavior, then run `M04` to test the wider database module.

| Scope | Example | Where it belongs |
|---|---|---|
| Module | M04 · Database engineering | Lab guide and workshop assignment |
| Project | P001 · Concurrent transactions | Project guide and implementation links |
| Exercise | 026 | Single workshop test or checked example |

Keep codes stable when titles change. Use sentence case for titles, lowercase hyphenated directory names for guides and snake_case for Python imports. Preserve published paths. The two digits after M match the lab directory prefix. Project numbers match the three digits in the guide path and never select workshop tests.

## How to extend a module

1. Open the guide with the engineering question and the invariant under test. Describe the component boundary, inputs, outputs and failure behavior.
2. Add a synthetic example with a successful case and a rejected input or failure. Document the command, expected result, tradeoff and limits. Link to the implementation and test.
3. Assign the exercise in [core.tsv](../lessons/workshop/core.tsv) only when it belongs in the required curriculum. Each row has three tab-separated fields containing the module label, required count and inclusive ranges. Each required ID belongs to one module. Electives remain in the full catalog.
4. Update the catalog and corresponding lab guide. Keep historical evidence tied to the revision that produced it. Review changes to counts against the curriculum tests.

## Verify the change

From the portfolio root with Python 3.11+ and SQLite, run the affected module and the catalog tests. The last command checks a sibling lab checkout offline.

```sh
python -m lessons.workshop M04
python -m unittest discover -s tests -p test_modules.py
python -m lessons.workshop.check_guides ../engineering-intelligence-lab
```

The runner reads local assignments and tests. The lab provides navigation and examples without a runtime dependency. The guide check covers titles, index links, ranges and example membership. It cannot assess teaching quality or establish production readiness.

[Rights and provenance](../NOTICE.md)
