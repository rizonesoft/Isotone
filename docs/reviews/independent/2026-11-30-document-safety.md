## Round 1: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T13:19:43Z
- Candidate: af91b82a8161567eb3fb69a92f7ec1aad8be541d
- Effort: medium
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 43
- Digest: a49db8fd80a658d0

### adversarial: needs-attention

1. **P1. Recovery can retire the only journal while the document name is empty.** Path: Power fails after the previous version has been durably renamed to its backup, before the next journal update. Evidence: traced `docs/dev/document-safety.md:34` to `docs/dev/document-safety.md:65`. The persisted state is still `TempWritten`. Recovery lists only the temp and retires the journal, leaving the original stranded at `backup_path`. The same gap exists one rename later: a durable commit with a `PreviousMovedAside` journal is classified as a newcomer at line 66, skipping protection transfer. Recovery needs rules for both sides of each rename.
2. **P1. A first save can delete a file the app has never read.** Path: A user chooses an absent name, then a sync client creates it before the save acquires its serializer slot. Evidence: traced `docs/dev/document-safety.md:19` to lines 30 and 37. The request has no expected digest, Step 1 reclassifies it as an existing-file save, and Step 8 takes the normal deletion branch because the mismatch check requires a digest. The incoming file is moved aside and deleted. Preserve the request’s expectation that the name was absent through the commit.
3. **P1. Protection rollback tries to restore the original into a name the save itself occupies.** Path: Applying protection fails after Step 6 installs the new file. Evidence: traced `docs/dev/document-safety.md:35` to line 36. The non-replacing restore necessarily encounters the committed new file. Step 7 then directs deletion of that file and journal retirement without retrying the restore. The original can remain under the backup name while the target is empty.
4. **P1. Recovery can change the protections of a different document.** Path: After a crash, a sync client replaces the committed target before the app restarts. Evidence: traced `docs/dev/document-safety.md:67`. The `Committed` handler applies the backup’s identity contract to whatever now occupies `target`, without a check that the file is still the committed version. A newcomer with a restrictive DACL can receive the old version’s broader DACL. An ambiguous target must be preserved and reported before any metadata mutation.

### consistency: needs-attention

5. **P2. The implementation direction violates the repository’s SDK boundary.** Path: The section writer follows the design to implement `save.cpp`. Evidence: traced `docs/dev/document-safety.md:87` against `AGENTS.md:82`. The design explicitly calls for a new direct-Windows implementation followed by migration. The governing rule requires new code to reach Windows through Impossible SDK. Filing the SDK request does not authorize the interim implementation.

### integration: needs-attention

6. **P2. Queued saves mistake the app’s own preceding revision for an external edit.** Path: Queue revision B while revision A is saving; both requests capture the same on-disk baseline. Evidence: traced `docs/dev/document-safety.md:15`, lines 19 and 21, and line 37. When B starts, A is on disk and B still expects the pre-A digest. B therefore returns `CompletedWithForeignBackup` and retains A even with no external writer. This also contradicts the two `Completed` results required by `todo/01-core/TODO-19-foundation-document-safety.md:73`.
7. **P1. A successful first save and its recovery both require a nonexistent previous file.** Path: Save an untitled document to an absent name, or restart after its commit. Evidence: traced `docs/dev/document-safety.md:30` to lines 36 and 67. Step 7 unconditionally applies identity from `prev_handle`, and `Committed` recovery unconditionally uses `backup_path`. Neither exists on this path. Only Step 8 explicitly skips release. Both live save and replay need a first-save branch that verifies the inherited protection.
8. **P2. Several exits bypass the required audit event.** Path: A disk-full write throws, or a successful save preserves a foreign backup. Evidence: traced `docs/dev/document-safety.md:33` and line 37 to line 39. Both exit before Step 10, and neither emits its own event. The foreign-backup return also bypasses journal retirement. The required partial byte count or conflict path therefore never reaches the audit consumer on these paths.

### quality: needs-attention

9. **P2. The initial journal has two incompatible publication protocols.** Path: The process dies midway through its first journal write. Evidence: traced `docs/dev/document-safety.md:31` against lines 43 and 63. Creating the final filename and then writing JSON can leave a visible truncated record. Publishing a fully flushed staging file by rename has different crash behavior. The recovery state list has no rule for the truncated record. Specify one publication protocol and what recovery does with an interrupted staging write.
10. **P3. The save table renders the access masks as extra columns.** `docs/dev/document-safety.md:30` and line 32 contain unescaped `|` characters inside inline code. Render the table as GitHub-flavored Markdown and the masks split the Action cell, displacing the barrier, state and invariant columns.

### optimization: approve

### source-defect: needs-attention

11. **P1. Saving an already encrypted document can write plaintext before encryption is applied.** Path: Save an EFS-encrypted file in a folder whose new files do not inherit encryption. Evidence: traced `docs/dev/document-safety.md:32` through lines 33 and 36. The temp receives a security descriptor, then receives and flushes document bytes. EFS is assigned to the post-commit step. A crash during the write leaves plaintext on disk. `docs/specs/2026-10-22-native-stack-design.md:90` requires establishing EFS access on the empty temp and refusing before writing if a required certificate is unavailable.
12. **P2. Round 4’s portable-volume requirement is mapped to the wrong log condition.** Path: A portable installation writes an encrypted checkpoint on exFAT. Evidence: traced `docs/dev/document-safety.md:74` against `docs/specs/2026-10-22-native-stack-design.md:91`. The cited flag describes rename durability. The requirement concerns the secondary-copy folder’s inability to enforce a user-and-SYSTEM DACL and requires that limitation to be logged. The rename flag cannot establish that the checkpoint writer handled or reported the missing protection.

### docs-drift: needs-attention

13. **P2. The assigned power-loss proof is absent from its owning section.** Path: A writer completes every §6 checklist item and test checkpoint. Evidence: traced `docs/dev/document-safety.md:79` to `todo/01-core/TODO-19-foundation-document-safety.md:131`, line 136 and line 141. The design says the “NTFS/ReFS power-loss harness is owned by `D01 T19 §6`.” That section specifies process termination and can pass with the OS cache intact. Its checkpoint never requires reconstructing either filesystem at a flush boundary or running the negative controls required by `docs/specs/2026-10-22-native-stack-design.md:95`.
14. **P2. The external-change watcher has no implementation item in the named sections.** Path: The §5 writer implements journal and checkpoint recovery, then the §6 writer reaches the reload proof. Evidence: traced `docs/dev/document-safety.md:86` to `todo/01-core/TODO-19-foundation-document-safety.md:122` through line 127 and line 138. The design assigns the watcher and reload/keep-editing action to those sections. Their executable items cover recovery and a proof named `ExternalSaveOfferedReload`, with no item specifying the folder subscription or the consuming app’s accept and decline behavior.

LENS adversarial: findings  
LENS consistency: findings  
LENS integration: findings  
LENS quality: findings  
LENS optimization: clean  
LENS source-defect: findings  
LENS docs-drift: findings  
HIGHEST: P1  
OVERALL: needs-attention

- Implemented (F1, P1 adversarial): added two-sided rename recovery rules for `TempWritten` (restores `backup_path` -> `target` if `target` is absent, or treats as `Committed` if `target` already hashes to `new_sha256`) and `PreviousMovedAside` (treats `target` matching `new_sha256` as `Committed`, not as a newcomer).
- Implemented (F2, P1 adversarial): added `SaveRequest::expect_absent`; Step 1 refuses when `expect_absent == true` and `target` already exists, never deleting an unread file.
- Implemented (F3, P1 adversarial): Step 7 Invariant 7 rollback moves `temp_handle` off `target` back to `temp_path`, marks `temp_handle` delete-on-close via held handle and closes it, and then restores `prev_handle` -> `target` (`replace = false`).
- Implemented (F4, P1 adversarial): `Committed` recovery verifies `target`'s current SHA-256 equals `new_sha256` before any metadata/contract mutation; if replaced by a newcomer, preserves and reports both without modifying `target`.
- Implemented (F5, P2 consistency): aligned Section 4 and Section 7 strictly with `AGENTS.md` (no direct Windows/COM/DirectX calls in new code; `save.cpp` waits on Impossible SDK `base` durable save primitives `1796044569697899-d99c22`).
- Implemented (F6, P2 integration): added queued baseline handoff in Section 3 so queued save B advances its effective expected digest to A's committed digest when A commits cleanly.
- Implemented (F7, P1 integration): added explicit `is_first_save == true` branches in Step 7 and `Committed` recovery (verifying inherited folder protection without referencing `prev_handle` or `backup_path`).
- Implemented (F8, P2 integration): routed every exit path (`Completed`, `CompletedWithForeignBackup`, `CompletedPendingCleanup`, `ConflictTargetOccupied`, `Failed`) through Step 10's single structured audit event, and ensured `CompletedWithForeignBackup` retires its journal cleanly in Step 9.
- Implemented (F9, P2 quality): unified journal publication onto one atomic staging protocol (`<journal>.stage` write + flush + atomic rename + dir flush) and defined recovery's rule for stray `.stage` files.
- Implemented (F10, P3 quality): removed unescaped `|` characters from the Step 1/Step 3 Markdown table cells.
- Implemented (F11, P1 source-defect): moved EFS encryption and target EFS user setup onto empty `temp_path` in Step 3 BEFORE writing the first byte (with preflight refusal in Step 1 if a required certificate is unavailable).
- Implemented (F12, P2 source-defect): separated portable-volume secondary-copy ACL logging (`folder_dacl_unsupported: true` in `D01 T19 §3`) from `weaker_rename_durability`.
- Implemented (F13, P2 docs-drift): added the NTFS/ReFS flush-boundary power-loss fault harness + three negative controls item to `D01 T19 §6` in `todo/01-core/TODO-19-foundation-document-safety.md`.
- Implemented (F14, P2 docs-drift): added the external-change folder watcher and reload/keep-editing offer item to `D01 T19 §5` in `todo/01-core/TODO-19-foundation-document-safety.md`.
