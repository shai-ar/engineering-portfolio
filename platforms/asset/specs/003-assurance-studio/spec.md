# ASSET Studio · Release contract

An engineer needs to turn an observed customer journey into a repeatable test without sending private data to a public service. A release reviewer needs to compare separate functional, performance and security evidence.

| Requirement | Acceptance |
|---|---|
| U01 | A visitor can record, edit, save and replay two synthetic product flows and export a versioned plan with browser and response assertions. |
| U02 | An imported HTTP archive yields a reviewable selection of safe GET metadata. The public page never sends the file or replays external traffic. |
| U03 | A loopback runner executes reviewed plans under operator-selected origin permissions. A separate public preview samples only the included product fixture. |
| U04 | Load, stress, soak and volume profiles use the bounded local scheduler. Display timing, errors and acceptance outcomes separately. |
| U05 | A Fortress ZAP review decision requires independent digest matches, fresh and complete evidence and an explicit passing gate. Reject expired, incomplete or malformed snapshots. Never launch scans or accept secrets on the public site. |
| U06 | A responsive public product site links to the working Studio, operating limits, installation and the project. Preserve the existing case archive. |
