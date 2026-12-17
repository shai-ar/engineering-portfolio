# Tasks · Security controls

- [x] T01 · S01–S02. Define profiles, JSON schemas and input validation. Check incompatible revisions and empty evidence.
- [x] T02 · S03–S05. Implement catalog predicates and one independent counterexample per control. Verify both OWASP category sets.
- [x] T03 · S06–S07. Reuse reporting and add bounded response policies. Verify redaction and single-request behavior.
- [x] T04 · S08. Test archive installation, container rehearsal, review the standards crosswalk and publish a versioned release.

The [security tests](../../test/security.test.mjs) exercise S01–S07. The [archive test](../../scripts/check-package.sh) and the [distribution workflow](https://github.com/shai-ar/engineering-portfolio/blob/main/.github/workflows/asset.yml) execute S08. Registry publication is verified separately for each revision.
