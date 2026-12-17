# Accessibility acceptance

ASSET uses the [W3C WCAG 2.2 Recommendation](https://www.w3.org/TR/WCAG22/) at levels A and AA as its engineering baseline. It runs the available axe-core rules tagged `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa` and `wcag22aa` on the top document after each configured UI journey. A failed rule blocks the automated check. Incomplete rules go to the review list. Neither a clean scan nor an empty review list establishes conformance.

## Design a test matrix

| State | Automated work | Human decision |
|---|---|---|
| Initial page | Use a UI check with no steps. Inspect labels, landmarks, names and contrast. | Read the heading structure with a screen reader. Check language and alternative text quality. |
| Keyboard journey | Use Tab, Shift+Tab, Enter and Escape with explicit focus assertions. | Check order, visible focus, traps and obscured controls. Include dialogs and error paths. |
| Small viewport | Check at 320 CSS pixels and at a desktop width. | Test reflow, text spacing, orientation and 200% zoom. Evaluate exceptions to target size. |
| Confirmation and recovery | Check status text in success and error states. | Listen to announcements, retry invalid input and test accessible authentication. |
| Other surfaces | Create separate cases for each page, state and product. | Inspect embedded frames, PDFs, media, mobile assistive technology and complete end-to-end processes. |

For a new defect record the build, state, browser and assistive technology versions, criterion, observed impact, responsible owner and retest result. Keep sensitive page content out of shared reports. A single tag can cover several criteria. Consult [Understanding WCAG 2.2](https://www.w3.org/WAI/WCAG22/Understanding/) and the [W3C evaluation methodology](https://www.w3.org/WAI/test-evaluate/conformance/wcag-em/) before making a claim.

## Determine the applicable obligations

Use the governing jurisdiction, product category, exemptions, contract and effective date to choose an acceptance baseline. Record the version applied for each release. Ask the responsible accessibility and legal reviewers to confirm scope.

| Context | Primary reference | What to verify |
|---|---|---|
| EU covered products and services | [European Accessibility Act, Directive 2019/882](https://eur-lex.europa.eu/eli/dir/2019/882/oj/eng) | Application from 28 June 2025, national implementation, transitions, service information and support obligations. |
| EU public sector | [Web Accessibility Directive](https://eur-lex.europa.eu/eli/dir/2016/2102/oj/eng) and [harmonised standards](https://digital-strategy.ec.europa.eu/en/policies/web-accessibility-standards) | Applicable edition and clauses of EN 301 549, monitoring, accessibility statement and feedback. |
| US state and local government | [DOJ Title II web and mobile rule](https://www.ada.gov/resources/2024-03-08-web-rule/) | WCAG 2.1 AA, applicable compliance date, covered services and exceptions. |
| US federal ICT | [Revised Section 508 standards](https://www.access-board.gov/ict/) | Applicable WCAG 2.0 A and AA requirements, documents, software and additional ICT provisions. |

A newer WCAG scan cannot establish every requirement in an earlier standard or a local law. Maintain an independent crosswalk, particularly for removed criteria and non-web obligations.
