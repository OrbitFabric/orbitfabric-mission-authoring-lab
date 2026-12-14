# Operating the local Create Gateway

Run from the lab checkout with CPython 3.12 and the installed pinned Core. Set M1_CORE to the exact read-only checkout and M2_STORE to a private operator-owned directory (0700) in a trusted parent. The store may be created by the CLI. Keep the environment, execution directory, interpreter and exchange-path selection under operator control. Linux with /proc, flock, directory fsync and renameat2(RENAME_NOREPLACE) is required.

The transport-independent operator API is m2.review.OperatorGateway(store, core). Operation names and keyword arguments below also apply to Python. Bind m2.gateway.AuthorOperations(gateway, session, source) to a single operator-selected session and submission directory when mediating author requests. It exposes discovery, submit, validation, inspection and history. Python object access inside the operator's process is trusted. The external author only exchanges selected files and responses.

Run `python -m m2 OPERATION` with one UTF-8 JSON object (up to 64 KiB) on stdin. Stdout carries one JSON object. Success has ok=true and result. An error has ok=false and error.code/message. Exit 0 means the operation succeeded. Exit 1 returns a persisted Core rejection with the full result. Exit 2 indicates a request, admission, conflict, missing revision or engineering review refusal. Exit 3 indicates configuration, custody integrity or infrastructure failure, including TIMEOUT. Failures never carry invented Core codes. The qualification-only environment hooks M2_TEST_INTERRUPT and M2_TEST_WORKER must be unset in ordinary use.

| Operation | Request fields | Result |
| --- | --- | --- |
| discover | {} for index, section for an indexed section, or reference for a path listed in core-references.json | Regenerated, verified Contract section or verified reference text and SHA-256 |
| create | {} | Random session identifier |
| submit | session, predecessor (null for first), source (operator-selected directory) | Immutable revision and predecessor |
| validate | session, revision | Immutable validation_id, report SHA-256, full M1 report and Gateway status |
| inspect | session, revision, optional include_bytes, attempt_offset | Manifest, context, review/custody axes, evidence, optional base64 YAML and paged attempt IDs/statuses |
| history | session, optional offset and limit (1..64, default 32) | Ordered candidate summaries, total, current and accepted event IDs |
| accept | session, revision, review (exact fields below) | Acceptance event ID for current eligible revision |
| export | session, revision, acceptance_id, destination | File and evidence digests at a fresh operator-selected destination |

For example, use the index to select a section and inspect its native declarations.

```bash
printf '%s\n' '{}' | python -m m2 discover
printf '%s\n' '{"section":"layout.json"}' | python -m m2 discover
printf '%s\n' '{}' | python -m m2 create
```

The submit directory has exactly mission/, scenarios/ (possibly empty) and context.json. Native files and engineering evidence remain separate. The frozen admission bounds are in DESIGN.md. A claim of engineer confirmation in context.json is reviewed as supplied evidence. No embedded reference is fetched from an author-selected URI.

## Exact engineering decision

Use inspect(include_bytes=true) to review declared YAML, source conflicts, ordered fact history and prior decisions. The reviewer supplies the full review object deliberately. The production API has no function that generates a positive decision. The synthetic review builder belongs exclusively to qualification.

| Review field | Content |
| --- | --- |
| validation_id, candidate_sha256, report_sha256, context_sha256 | Exact validation event, M1 candidate manifest, M1 report and canonical context identifiers |
| core, contract_sha256, policy | Exact values from the reviewed bound manifest |
| decision | M1 decision object with id, identified reviewer in authority, decision reference and rationale |
| source_review | Nonblank engineering rationale for source fidelity of these declarations |
| scope, engineering_fidelity | Explicit STATIC_DECLARATIONS and ENGINEER_REVIEWED |
| scenario_scope | STATIC_SCENARIOS, or MISSION_ONLY_NOT_RUN when there are no scenario declarations |
| decision_reviews | Object keyed by every claimed decision ID with a nonblank reviewer disposition |
| issue_reviews | Object keyed by every issue ID, including closed resolutions and open deferred questions, with individual dispositions |
| warning_reviews | One M1 warning_sha256 and nonblank disposition for each distinct actual warning |

The operator supplies the review on stdin to accept. Preserve the resulting acceptance_id. Export requires it alongside the same session and revision. The export directory contains workspace/{mission,scenarios} and evidence/{candidate,validation,context,acceptance,export}.json. The candidate, validation and acceptance files are original M2 event records. Their byte digests equal their event IDs. The context file preserves admitted bytes; the M1 manifest binds its canonical JSON identity separately. The operator owns the destination parent (0700). At each destination evidence/export.json records that export independently of the session history.

## Filesystem and restart

Under STORE/SESSION, HEAD points to an event in objects/HASH/event.json. Submission event directories also contain context.json and workspace/. Other event directories carry the validation, infrastructure attempt or acceptance inline. lock serializes all operations for this session. A staged event becomes visible only after a flushed HEAD replacement. Opening a session validates the chain and all snapshots and recovers unreachable staging. last-rejection.json retains at most one structured transport error outside candidate history.

After process failure, call history and inspect before retrying. Check the named export destination and its manifest if a client lost the response after rename. A hard interruption before export rename can leave a private hidden .m2-export-* staging directory in the operator's destination parent. It has no publication authority. A retry creates a fresh stage. The operator may remove the identified abandoned stage offline after checking that no export is active. No automatic sweep touches unrelated destination directories. Interrupted initialization can likewise leave a hidden .init-* scratch directory outside session names.

Source files are copied using no-follow directory handles and O_PATH handles to regular files, bounded reads and before/after identity checks. Admitted files can reflect different instants during a concurrent author edit. The snapshot defines the reviewed bytes. Integrity checks assume a trusted operator, host and filesystem. Replacing the complete trusted store with a previously valid copy is outside the rollback guarantees. Process death around publication was exercised. Media and hardware power-loss testing remain outside the evidence.
