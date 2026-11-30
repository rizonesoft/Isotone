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

## Round 2: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T13:25:43Z
- Candidate: b7330106f3bb9e66b37916c1c357042911c5741c
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 39
- Digest: 53e31a3b908e0dba

## adversarial: needs-attention

1. **P1. A journal can direct recovery to move an unrelated file.** `docs/dev/document-safety.md:72`. **Path:** A user opens a shared project folder containing a crafted `TempWritten` journal. **Evidence:** traced lines 52–54 and 67–76. Set `target` to an absent name and `backup_path` to an existing, unrelated file the user can rename. Recovery checks absence and existence, then restores the alleged backup. No rule confines the names to the journal’s directory, validates their relationship to the target, or checks the backup digest before moving it. Non-replacing rename protects the destination, but the unrelated file still disappears from its original name.

2. **P1. Equal document bytes authorize changing a different file’s protections.** `docs/dev/document-safety.md:82`. **Path:** After a crash, a sync client restores the same document bytes with a tighter DACL, or changes the named streams without changing the primary stream. **Evidence:** traced lines 80–82. The replacement passes the `new_sha256` check, so recovery copies security metadata from `backup_path` onto it. That can broaden access to the replacement. The backup used as the source of protection is also accepted by path alone. Round 1 finding 4 remains open.

## consistency: needs-attention

3. **P2. First-save protection rollback still requires a nonexistent previous handle.** `docs/dev/document-safety.md:40`. **Path:** A user saves an untitled document and the Step 7 flush fails. **Evidence:** traced lines 34, 36 and 40. First save creates no `prev_handle`. The rollback removes the new file and then unconditionally restores `prev_handle` to `target`. The contract needs a first-save failure exit after removing the held new file, including the directory barrier and audit outcome. This is the remaining failure branch of Round 1 finding 7.

## integration: needs-attention

4. **P1. A crash during protection rollback can leave the document name empty permanently.** `docs/dev/document-safety.md:80`. **Path:** Protection transfer fails during an existing-document save. The process terminates after Step 7 moves the new file off `target` and before it restores the original. **Evidence:** traced lines 39–40 and 79–80. The journal still says `Committed`. On restart its missing-target branch reports the backup and retires the journal. The original remains at `backup_path`, and opening the document at its saved name fails. The rollback needs a recoverable transition of its own. Round 1 findings 1 and 3 are not fully resolved.

5. **P2. A failed commit-state publication has no defined outcome.** `docs/dev/document-safety.md:39`. **Path:** The non-replacing commit rename succeeds, then a full disk prevents publication of `Committed`. **Evidence:** traced lines 37–43. Step 6 handles rename errors only. Its publication failure occurs after the new file takes the target name and before Step 7 makes its protections durable. The earlier rollback rules and the later `CompletedPendingCleanup` rule cover neither the caller’s outcome nor who finishes protection transfer if the process continues.

## quality: needs-attention

6. **P3. The journal producer and schema disagree on a field name.** `docs/dev/document-safety.md:35`. Compare Step 2’s persisted `actual_prev_sha256` with `actual_previous_sha256` in the schema at line 59. An independently implemented writer and recovery reader can follow their respective sections and disagree about the same record.

## optimization: approve

## source-defect: needs-attention

7. **P1. Recovery can retire the journal without reporting the displaced original.** `docs/dev/document-safety.md:74`. **Path:** Step 5 moves the original aside, the process dies before publishing `PreviousMovedAside`, and a sync client creates a different file at `target` before restart. **Evidence:** traced lines 38 and 71–74 against the recovery proof at `docs/specs/2026-10-22-native-stack-design.md:95`. With `TempWritten` durable, an occupied target, and a digest different from `new_sha256`, recovery takes “otherwise,” lists only `temp_path`, and retires the journal. The original survives under a random backup name that the user is never told about.

## docs-drift: needs-attention

8. **P2. The implementation contract still assigns SDK migration to a later section.** `todo/01-core/TODO-19-foundation-document-safety.md:70`. **Path:** A section writer follows item 11 when deciding whether to start `save.cpp` against Windows APIs. **Evidence:** traced its statement “shipping migration owned by `D01 T28 §1`” against `docs/dev/document-safety.md:102`, which requires the SDK primitive to land **before** coding `save.cpp`. The TODO still describes the deferred migration that Round 1 finding 5 rejected.

LENS adversarial: findings  
LENS consistency: findings  
LENS integration: findings  
LENS quality: findings  
LENS optimization: clean  
LENS source-defect: findings  
LENS docs-drift: findings  
HIGHEST: P1  
OVERALL: needs-attention

## Round 3: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T13:30:09Z
- Candidate: d30075d8aba200823748dfd9a84038ec44e22c14
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 37
- Digest: 0bca839c38b32ca9

### adversarial: needs-attention

1. **P1. Recovery trusts a journal to supply its own proof of ownership.** `docs/dev/document-safety.md:76`. **Path:** A user opens a shared project folder containing a fabricated journal and a sibling file named to match the backup convention. **Evidence:** traced lines 75, 76 and 89. The journal supplies the expected hash and may leave `prev_file_id_128` empty. With the target name absent, recovery accepts the sibling and renames it to the document name. Directory confinement limits where the operation happens, but nothing establishes that Isotone initiated the save. Require an independently trusted transaction record before an automatic rename or protection change. Uncorroborated journals can still be reported.

### consistency: needs-attention

2. **P2. The writer can produce a journal that admission rejects.** `docs/dev/document-safety.md:75`. **Path:** A user saves a document named `draft..final.stilus` and the process stops after moving the original aside. **Evidence:** traced lines 33, 38, 75 and 89. Step 0 embeds the valid target filename in the journal and sibling names. The admission rule says “no `..`”, so a literal implementation rejects the journal before recovery can restore the original. Specify rejection of the `..` path component while allowing consecutive dots inside a bare filename.

### integration: needs-attention

3. **P1. A full disk can prevent the protection rollback from starting.** `docs/dev/document-safety.md:40`. **Path:** An existing-document save reaches Step 7 and runs out of space while copying a required named stream. **Evidence:** traced lines 39, 40 and 93. Step 7 requires a newly staged, flushed `RollingBack` journal before moving either held file. If that publication also fails, the protocol gives the caller no outcome and leaves the incompletely protected revision at the target name. The write-independent rollback at line 39 applies only before Step 7. Define a durable transition that can enter rollback even when no further journal allocation succeeds.

4. **P2. A rollback conflict returns a path to new data that was already deleted.** `docs/dev/document-safety.md:40`. **Path:** A sync client occupies the target name between moving the failed revision aside and restoring the original. **Evidence:** traced lines 39 and 40. Step 7 marks the new revision delete-on-close and closes its handle *before* attempting restoration. It then returns `ConflictTargetOccupied`, whose contract names a `new_data_path` for the caller. Give this rollback outcome its actual surviving paths so the UI does not offer a missing revision.

### quality: approve

### optimization: approve

### source-defect: needs-attention

5. **P1. Recovery mistakes its own partially applied metadata for a replacement file and abandons protection repair.** `docs/dev/document-safety.md:77`. **Path:** A save copies the original creation time to the committed file, then the process dies before applying a required named stream such as Mark of the Web. **Evidence:** traced lines 36, 40, 77 and 93. The journal still says `Committed`. The file retains its recorded volume and file ID, but Step 7 itself changed its creation time. Recovery compares it with the temporary file’s original creation time, fails identity verification and retires the journal. The required stream can remain missing permanently. The governing proof explicitly requires recovery to finish this transfer (`docs/specs/2026-10-22-native-stack-design.md:95`). Identity verification must account for metadata changes the protocol itself makes.

6. **P1. An equal-content newcomer still hides the displaced original from the recovery report.** `docs/dev/document-safety.md:86`. **Path:** Step 5 moves the original aside, the process dies before publishing `PreviousMovedAside`, and a sync client restores the new revision’s bytes under a different file ID. **Evidence:** traced lines 84 through 87. The occupied target fails line 85’s identity check but also fails line 86’s *different digest* condition. The fallback assumes the backup is absent, although it exists. Recovery therefore has no branch that reports the displaced original on this path. Use the failed committed-file identity check to select the newcomer branch, as line 91 already does.

### docs-drift: needs-attention

7. **P2. The recovery instructions still promise a temporary file for every persisted conflict.** `docs/dev/document-safety.md:102`. The sentence “list `backup_name` (if `!is_first_save`), `target_name`, and `temp_name` for the user” is false for the new Step 7 conflict producer. **Path:** The app restarts after Step 7 publishes `ConflictTargetOccupied` during a failed restoration. **Evidence:** traced lines 40 and 102. Step 7 has already deleted the temporary file. Recovery must report which versions actually survived and distinguish this case from the Step 6 conflict that preserves all three.

LENS adversarial: findings  
LENS consistency: findings  
LENS integration: findings  
LENS quality: clean  
LENS optimization: clean  
LENS source-defect: findings  
LENS docs-drift: findings  
HIGHEST: P1  
OVERALL: needs-attention

## Round 4: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T13:34:17Z
- Candidate: 0b666af4b0d6347a4f3c5d58b0717e8801f9f5d4
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 31
- Digest: 2b5a9d987464cd22

### adversarial: needs-attention

1. **P1. Recovery can copy a changed backup DACL onto the saved document.** `docs/dev/document-safety.md:81`. **Path:** A save crashes after publishing `Committed`. Before recovery, a shared-folder permission change loosens the displaced original’s DACL in place. **Evidence:** traced. Step 1 records `prev_dacl_sha256` at line 34, but backup verification at line 81 checks only primary-stream bytes and file identity. Both survive a DACL change. Line 82 checks the target’s DACL, then line 101 copies protections from the backup. The recovered document can consequently grant access that it denied when saved. Verify the source DACL against its recorded digest before copying it.

### consistency: approve

### integration: needs-attention

2. **P1. A sharing violation can retire the journal that recovery still needs.** `docs/dev/document-safety.md:99`. **Path:** After a crash in Step 7, an editor holds the committed target open for writing when recovery starts. **Evidence:** traced. Line 82 requires a read-only-sharing open to verify target identity. That open cannot succeed while the writer holds its handle. Line 99 retires the journal on failed verification, while line 101’s pending-and-retry rule applies only after verification passes. Distinguish an unavailable verification result from a proven mismatch and retain the journal on the sharing violation. Otherwise the required protection transfer can remain incomplete after the editor closes.

### quality: needs-attention

3. **P2. The journal authentication input is self-referential.** `docs/dev/document-safety.md:35`. **Path:** Every save computes a MAC when publishing `Prepared`, and recovery must reproduce it after restart. **Evidence:** traced. Lines 35 and 79 specify a MAC over “all journal fields,” and line 73 makes `journal_mac` one of those fields. The writer cannot implement that instruction directly, and independent implementations can also serialize the same JSON fields differently. Define the exact authenticated bytes, including how the parent path is encoded, and explicitly exclude `journal_mac`.

### optimization: approve

### source-defect: approve

### docs-drift: needs-attention

4. **P2. The section contract still promises a new-data path for every occupied-target conflict.** `todo/01-core/TODO-19-foundation-document-safety.md:70`. The stale clause is “`ConflictTargetOccupied` with previous, target, and new-data paths”. **Path:** A sync client occupies the target during rollback after the failed revision has been deleted. **Evidence:** traced. `docs/dev/document-safety.md:39` explicitly returns `new_data_path = std::nullopt` on this path. A caller implemented from the TODO contract can offer a revision that no longer exists. Qualify the contract so callers distinguish the initial rename conflict from a rollback conflict.

LENS adversarial: findings  
LENS consistency: clean  
LENS integration: findings  
LENS quality: findings  
LENS optimization: clean  
LENS source-defect: clean  
LENS docs-drift: findings  
HIGHEST: P1  
OVERALL: needs-attention

## Round 5: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T13:37:52Z
- Candidate: e3edb687bf012d2c0208e26da3f591f280f541fa
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 29
- Digest: d22211d4008a7da4

### adversarial: needs-attention

1. **P1. Recovery authenticates the backup’s DACL but can still copy altered security metadata.** `docs/dev/document-safety.md:81`. **Path:** After a crash with a `Committed` journal, a user or synchronization tool changes a named stream on the displaced original before recovery runs. **Evidence:** traced. Changing that stream preserves the primary-stream hash, file ID, and DACL checked at line 81. If Step 7 had not yet copied any streams, the target’s empty stream set also passes line 82. Line 101 then copies the altered stream under the file identity contract at line 40. Bind the metadata that recovery will copy to the authenticated journal, and verify and copy the same captured values.

### consistency: approve

### integration: needs-attention

2. **P1. Earlier journal states can still retire a save on a sharing violation.** `docs/dev/document-safety.md:96`. **Path:** The commit rename succeeds, the process crashes before publishing `Committed`, and another editor opens the target for writing. Recovery sees `PreviousMovedAside`, although the new document already occupies the target. **Evidence:** traced. Line 82 returns `Busy`. Line 95 handles a verification pass, but line 96 directs recovery to retire the journal when verification fails, without limiting that branch to `Mismatch`. Following that state table loses the retry needed to finish Step 7. Line 91 has the same ambiguity for `TempWritten`. Dispatch `Busy` explicitly before either state can retire the journal.

### quality: approve

### optimization: approve

### source-defect: approve

### docs-drift: needs-attention

3. **P2. The recovery guide still promises three survivors for every Step 6 conflict.** `docs/dev/document-safety.md:108`. The stale clause is “Step 6 conflict preserves all three”. **Path:** A sync client occupies the target during Step 6 rollback after the failed revision has been deleted. **Evidence:** traced. Step 6 at line 39 returns `new_data_path = std::nullopt` on that path. The revised section contract at `todo/01-core/TODO-19-foundation-document-safety.md:70` explicitly covers rollback in both Steps 6 and 7. Line 108 still tells recovery implementers to distinguish the cases by step number. The distinction is whether the initial commit rename failed or rollback had already deleted the revision.

LENS adversarial: findings  
LENS consistency: clean  
LENS integration: findings  
LENS quality: clean  
LENS optimization: clean  
LENS source-defect: clean  
LENS docs-drift: findings  
HIGHEST: P1  
OVERALL: needs-attention

## Round 6: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T13:41:11Z
- Candidate: ba469f9a400d75d1da8caf82b609d128e560b586
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 33
- Digest: 426054eda77f6fee

### adversarial: needs-attention

1. **P1. Recovery can restore a backup whose protections changed after the crash.** `docs/dev/document-safety.md:82`. **Path:** A save moves the original aside and crashes. Before recovery, another process changes the backup’s DACL or a named stream in place. **Evidence:** traced. Line 82 requires the full contract digest only before *copying* metadata. The restore at line 97 can therefore accept the unchanged primary bytes and file ID, then rename the modified file back to the document name. Verify the contract on the held backup handle before authorizing either operation.

### consistency: approve

### integration: needs-attention

2. **P2. Target verification depends on a backup that the caller has yet to verify.** `docs/dev/document-safety.md:83`. **Path:** Recovery resumes an existing-file save interrupted after Step 7 copied a named stream but before `ContractApplied` was published. **Evidence:** traced. Line 83 requires comparing the target’s streams with those of the *verified* backup. Lines 101 and 103 run target verification first and only start backup verification after the target returns `Verified`. Specify the acquisition order and retain both handles through comparison and transfer. A sharing violation on either handle must leave the journal pending.

### quality: needs-attention

3. **P2. The contract digest has no reproducible byte encoding.** `docs/dev/document-safety.md:34`. **Path:** One app version writes the journal, crashes, and a later version recovers it. **Evidence:** traced. Line 34 lists digest inputs and sorts streams but leaves the representation of stream names, EFS thumbprint ordering, and field boundaries unspecified. Two implementations can hash the same unchanged backup differently. Line 103 then retires the journal while protection transfer is incomplete. Line 80 defines the outer MAC encoding, which authenticates the stored digest but cannot reproduce it. Define the inner encoding and give it a test vector.

### optimization: approve

### source-defect: needs-attention

4. **P1. Legitimate mid-save encryption is classified as backup tampering, leaving the committed revision in plaintext.** `docs/dev/document-safety.md:103`. **Path:** The governing spec explicitly exercises a target encrypted mid-save, a crash after plaintext commit, and a reader holding the new file open through restart. **Evidence:** traced. Step 1 at line 34 hashes the *initial* EFS state. Step 7 at line 40 recognizes that the displaced version can acquire encryption later. After the reader closes, recovery compares that legitimately encrypted backup with the initial digest, returns `Mismatch`, and retires the journal. The required outcome is to encrypt the new file after the handle is released (`docs/specs/2026-10-22-native-stack-design.md:95`). The protocol needs an authenticated record of the displaced version’s final contract before committing the new version.

### docs-drift: needs-attention

5. **P2. The traceability summary promises a recovery outcome the new digest check prevents.** `docs/dev/document-safety.md:117`. The stale clause is “mid-save encryption is applied in Step 7 or rolled back under Invariant 7.” **Path:** Restart after the plaintext commit in finding 4. **Evidence:** traced. Line 103 directs recovery to leave both files untouched and retire the journal. Neither application nor rollback occurs. Reconcile the summary with the corrected recovery sequence and its crash checkpoint.

LENS adversarial: findings  
LENS consistency: clean  
LENS integration: findings  
LENS quality: findings  
LENS optimization: clean  
LENS source-defect: findings  
LENS docs-drift: findings  
HIGHEST: P1  
OVERALL: needs-attention

## Round 7: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T13:44:32Z
- Candidate: a98eeede65c025777f0a2b3d939556623f3ec550
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 33
- Digest: 11f10447ac2d3774

### adversarial: needs-attention

1. **P1. A crash can leave the document name empty after recovery.** `docs/dev/document-safety.md:38`. **Path:** Another program tightens the target’s DACL during a save. Power fails after Step 5 moves the original to `backup_name` and flushes the directory, but before it publishes `PreviousMovedAside`. **Evidence:** traced. The durable `TempWritten` journal still contains the Step 1 digest (`:34`, `:37`). The genuine backup now has the tightened DACL. Verification at `:82` returns `Mismatch`, and `:93` retires the journal with the target absent. The refreshed digest must be durable before the move it authorizes, with metadata changes accounted for across that boundary.

### consistency: approve

### integration: needs-attention

2. **P2. Step 5 refreshes the contract digest but leaves the creation time used by recovery stale.** `docs/dev/document-safety.md:38`. **Path:** A sync client corrects the original’s creation time during a save. Step 7 copies that time to the replacement, then the process dies before publishing `ContractApplied`. **Evidence:** traced. The refreshed digest at `:38` authenticates the corrected time, but `prev_creation_time` still holds the Step 1 value. Target verification at `:84` accepts only that old value or the temporary file’s initial time. At `:103`, recovery consequently retires a genuine transaction while contract transfer may still be incomplete. Publish the creation time from the same snapshot used to compute the digest.

### quality: needs-attention

3. **P2. The contract encoding still leaves the file-attribute mask unspecified.** `docs/dev/document-safety.md:83`. **Path:** An app update recovers a journal written by the previous version for a document with the archive attribute set. **Evidence:** traced. Two implementations can disagree about whether to include that bit under “masked to persistent attributes.” Both pass the all-zero test vector at `:83`, but their digests differ for the real file, causing `:82` to reject an unchanged backup. Specify the numeric mask and add a nonzero vector that distinguishes included and excluded bits.

### optimization: approve

### source-defect: needs-attention

4. **P1. The digest omits the mandatory integrity label’s policy.** `docs/dev/document-safety.md:83`. **Path:** After a crash, a security-management tool changes the mandatory label policy on the displaced file while retaining its integrity-level SID. **Evidence:** traced. The governing contract explicitly includes the label **with its policy** at `docs/specs/2026-10-22-native-stack-design.md:90`. The encoding at `docs/dev/document-safety.md:83` includes only `mandatory_label_sid`. Changing the policy mask alone therefore leaves the digest unchanged, and `:82` authorizes restoration or transfer of the altered protection. Include the mandatory-label ACE policy mask in the encoding.

### docs-drift: needs-attention

5. **P2. The backup-verification rule promises detection the encoding cannot provide.** `docs/dev/document-safety.md:82`. The false clause is “any post-crash tampering with the backup's DACL, attributes, or named streams blocks both restore and copy.” **Path:** A backup’s file attribute outside the digest’s persistent mask changes before recovery. **Evidence:** traced. Line `:83` expressly masks file attributes. With primary bytes, identity, and encoded fields unchanged, `:82` returns `Verified`. Name the covered attributes consistently in both places so implementers can tell which changes must block recovery.

LENS adversarial: findings  
LENS consistency: clean  
LENS integration: findings  
LENS quality: findings  
LENS optimization: clean  
LENS source-defect: findings  
LENS docs-drift: findings  
HIGHEST: P1  
OVERALL: needs-attention

## Round 8: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T13:48:23Z
- Candidate: e8ed29ff11fccf99a245a7dc4a0c03d5197e89ea
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 31
- Digest: d7209a0e7c8f0099

### adversarial: needs-attention

1. **P1. The backup digest misses a change to DACL inheritance.** `docs/dev/document-safety.md:83`. **Path:** After a crash, an administrator enables inheritance on the displaced file. If its parent has no inheritable ACEs, the DACL entries can stay byte-for-byte identical while the file loses protection against future inherited grants. **Evidence:** traced. Line 83 serializes the DACL bytes but omits `SE_DACL_PROTECTED`, which lives in the security descriptor’s control field. Line 82 therefore returns `Verified`, and line 104 authorizes copying the changed protection to the saved document. Include the DACL protection flag in the encoding and distinguish the two settings in a test vector.

### consistency: approve

### integration: needs-attention

2. **P2. The new recovery branch can retire the only record naming the unsaved revision without reporting its path.** `docs/dev/document-safety.md:87`. **Path:** Step 5 moves the original aside. A sync client occupies the target name, and the process dies before Step 6. The backup’s metadata has changed since the durable `TempWritten` snapshot. **Evidence:** traced. Step 4 at line 37 left the complete new revision at `temp_name`. With a present target and `ContractChanged`, line 87 directs recovery to report “both files” and retire. Line 96 requires all three paths for this `TempWritten` conflict. Following the global instruction omits the file containing the user’s edits. Preserve the state-specific survivor list when dispatching `ContractChanged`.

### quality: approve

### optimization: approve

### source-defect: needs-attention

3. **P1. Round 7’s missing-target failure still requires user intervention.** `docs/dev/document-safety.md:38`. **Path:** A permissions change tightens the original DACL during save. Power fails after the Step 5 directory flush but before `PreviousMovedAside` is durable. **Evidence:** traced. The surviving `TempWritten` record at line 37 authenticates the earlier DACL. On restart, lines 82 and 87 leave the original at `backup_name` and offer Restore. Dismissing the prompt or running recovery unattended leaves the document path empty. Invariant 1 at `docs/specs/2026-10-22-native-stack-design.md:88` requires a complete old or new version at that path after recovery. Retaining the journal improves recoverability but does not meet that invariant.

### docs-drift: needs-attention

4. **P2. The `Committed` state table still instructs recovery to retire a journal the new rule requires it to keep.** `docs/dev/document-safety.md:105`. The stale sentence is “If `target_name` is absent and no verifiable `backup_name` exists: report any surviving files and retire the journal.” **Path:** Recovery finds an absent target and a surviving backup whose primary bytes and file ID match but whose contract digest has changed. **Evidence:** traced. Line 82 returns `ContractChanged`, so no backup qualifies as `Verified`. Line 105 directs retirement for that condition, while line 87 requires retention for confirmed Restore. Restrict the fallback to a missing backup or a proven `Mismatch`.

LENS adversarial: findings  
LENS consistency: clean  
LENS integration: findings  
LENS quality: clean  
LENS optimization: clean  
LENS source-defect: findings  
LENS docs-drift: findings  
HIGHEST: P1  
OVERALL: needs-attention

## Round 9: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T14:00:18Z
- Candidate: a0519c80f4318d0390950002eb4b78d46889a45b
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 35
- Digest: ad6f7cbb843a0f73

### adversarial: needs-attention

1. **P1. Recovery can restore a different file as the original when the filesystem supplies no stable file ID.** `docs/dev/document-safety.md:82`  
   **Path:** A save on a network share crashes after moving the original aside. Before recovery, a sync client replaces the backup with a copy that has the same primary-stream bytes but different permissions or named streams.  
   **Evidence:** traced. Line 34 permits an empty `prev_file_id_128`. Line 82 then skips the record-identity check, accepts the matching primary hash, and returns `ContractChanged` for the metadata difference. Line 83 automatically restores that file on the premise that it is the exact original record. The journal MAC authenticates the recorded fields, not the file currently occupying the backup name. Require positive record identity for the `ContractChanged` restore exception. When identity is unavailable, preserve and report the candidate.

### consistency: approve

### integration: needs-attention

2. **P2. A protection-copy refusal has conflicting outcomes when the target is busy.** `docs/dev/document-safety.md:106`  
   **Path:** Recovery opens a displaced backup whose metadata changed after the crash, while another application holds the committed target open for writing.  
   **Evidence:** traced. Line 84 directs recovery to report the surviving files and retire the journal on `ContractChanged`. Line 106 instead directs it to open and verify the target after checking the backup. A sharing violation then retains the journal and retries, even though the backup result already forbids the copy. Dispatch `ContractChanged` and `Mismatch` immediately after backup verification. Only `Verified` needs target verification on this path.

### quality: approve

### optimization: approve

### source-defect: approve

### docs-drift: needs-attention

3. **P2. The recovery rationale promises record identity on filesystems where the save protocol never established it.** `docs/dev/document-safety.md:83`  
   **Path:** A writer implementing unattended recovery for a destination that returned no file ID follows the statement that “`backup_name` IS the exact original file record.”  
   **Evidence:** traced. Line 34 captures an ID only “where supported,” and line 82 expressly makes comparison conditional on a nonempty ID. Qualify the rationale and carry that condition into the global restore rule at line 89 so implementers cannot authorize an automatic restore from a content match alone.

LENS adversarial: findings  
LENS consistency: clean  
LENS integration: findings  
LENS quality: clean  
LENS optimization: clean  
LENS source-defect: clean  
LENS docs-drift: findings  
HIGHEST: P1  
OVERALL: needs-attention

## Round 10: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T14:04:00Z
- Candidate: 65f6def5cb55fada958d13668b83790a3d78a786
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 35
- Digest: 1a88ceaa7af1bbf0

### adversarial: needs-attention

1. **P1. Recovery can overwrite a named stream edited after the crash.** `docs/dev/document-safety.md:106`  
   **Path:** An overwrite reaches `Committed`, Step 7 copies a named stream, and the app crashes before publishing `ContractApplied`. A sync client updates that stream on the committed target before recovery.  
   **Evidence:** traced. Line 87 checks the primary-stream hash, file ID, creation time, DACL, and whether the target’s stream names are a subset of the backup’s. Editing an existing stream changes none of those values. Line 106 then authorizes copying the contract from the backup, including the older stream contents specified at line 40. Require each already-present stream to match the verified backup’s stream digest before authorizing the copy. An unexpected digest must preserve both files for the user.

### consistency: needs-attention

2. **P2. The restore rule gives different answers for a network share that supplies a file ID.** `docs/dev/document-safety.md:96`  
   **Path:** A save to a network share returns a nonempty file ID at Step 1. The app crashes after moving the original aside, and recovery finds matching primary bytes and file ID but changed metadata.  
   **Evidence:** traced. Line 11 supports network shares, and line 34 captures the ID wherever supported. Line 83 restricts automatic `ContractChanged` restore to positive identity on **local** NTFS/ReFS. Lines 96, 101, 104, and 110 authorize restore from a nonempty matched ID alone. An implementation following the state table can therefore rename a backup that the admission rule excludes. Define the eligibility predicate once and specify the preserve-and-report outcome for every destination outside it.

### integration: approve

### quality: approve

### optimization: approve

### source-defect: approve

### docs-drift: needs-attention

3. **P2. Step 7 still promises a restore that `Committed` recovery now expressly declines.** `docs/dev/document-safety.md:40`  
   **Path:** On a share without stable IDs, a full disk prevents publication of `RollingBack`. The process exits after moving the new file off the target name. Backup verification subsequently returns `ContractChanged`.  
   **Evidence:** traced. Line 40 justifies proceeding with rollback because “`Committed` recovery also restores `backup_name` -> `target_name` when `target_name` is absent.” Line 104 instead requires recovery to report the surviving files and retire the journal on this path. Qualify the Step 7 rationale so implementers know when rollback can leave the document available only under the backup name.

LENS adversarial: findings  
LENS consistency: findings  
LENS integration: clean  
LENS quality: clean  
LENS optimization: clean  
LENS source-defect: clean  
LENS docs-drift: findings  
HIGHEST: P1  
OVERALL: needs-attention

## Round 11: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T14:07:23Z
- Candidate: 4ae8e98236707ec19f557f90a94fb5dae9eb783e
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 39
- Digest: 6c00c1f6581ebe06

### adversarial: needs-attention

1. **P1. Recovery can undo a post-crash security change on the committed target.** `docs/dev/document-safety.md:87`  
   **Path:** An overwrite reaches `Committed`, the app crashes, and the user encrypts the target before reopening the app. The backup is unencrypted.  
   **Evidence:** traced. Line 87 checks the target’s primary bytes, file ID, creation time, DACL, and named streams. Enabling EFS can leave all of those values unchanged. Line 106 then authorizes applying the backup’s full contract, which includes EFS state at line 85. Recovery can therefore reverse the user’s encryption change. Before replaying a protection field, recovery needs evidence that its current value is an expected intermediate value.

2. **P2. Recovery can recreate a named stream the user deliberately removed.** `docs/dev/document-safety.md:87`  
   **Path:** Step 7 copies `Zone.Identifier`, the app crashes before publishing `ContractApplied`, and the user unblocks the committed file before recovery.  
   **Evidence:** traced. Line 87 checks the digest of each stream *present on the target*. Removing the stream leaves nothing to compare, so verification passes. Line 106 then copies the stream back from the backup. The journal cannot distinguish a stream Step 7 never copied from one the user subsequently removed. That ambiguity needs a preserve-and-report outcome or durable evidence of transfer progress.

### consistency: approve

### integration: needs-attention

3. **P2. `TempWritten` recovery invokes a verifier whose required backup does not yet exist.** `docs/dev/document-safety.md:97`  
   **Path:** An existing document has a named stream. The process exits after Step 4 publishes `TempWritten` and before Step 5 moves the original. Recovery finds the original at `target_name`, the new revision at `temp_name`, and no `backup_name`.  
   **Evidence:** traced. Line 97 directs recovery to run Target Identity Verification whenever the target exists. Line 87 requires comparing its streams against an already-verified, held backup. Line 99 supplies the intended no-backup disposition only after the verifier call. Dispatch the absent-backup case before requesting that handle so this ordinary interruption has a defined outcome.

### quality: approve

### optimization: approve

### source-defect: approve

### docs-drift: needs-attention

4. **P2. Step 6 still promises unconditional backup restoration.** `docs/dev/document-safety.md:39`  
   **Path:** On a network share, publishing `Committed` fails after the rename. The app exits during rollback with the target name free, and a sync client changes the backup’s metadata before recovery.  
   **Evidence:** traced. Line 39 says “the durable `PreviousMovedAside` or `TempWritten` journal already restores `backup_name` if the process dies mid-rollback.” Lines 96 and 101 instead require recovery to preserve and report the backup when verification returns `ContractChanged` and local record identity is unverified. The candidate qualified the same promise in Step 7 but left Step 6 describing the old behavior.

LENS adversarial: findings  
LENS consistency: clean  
LENS integration: findings  
LENS quality: clean  
LENS optimization: clean  
LENS source-defect: clean  
LENS docs-drift: findings  
HIGHEST: P1  
OVERALL: needs-attention

## Round 12: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T14:12:32Z
- Candidate: 6c6d4d9088859a23d84234de009253bcb0f37ba5
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 39
- Digest: 21bb2184835a02eb

### adversarial: needs-attention

1. **P1. A security change after verification can still be overwritten.** `docs/dev/document-safety.md:107`  
   **Path:** Recovery verifies an interrupted save. Before it copies the backup’s DACL, the user tightens the committed target’s DACL.  
   **Evidence:** traced. Line 85 samples the target digest and `ChangeTime` under a handle with read-only sharing. Line 107 then authorizes a separate metadata write through that handle. The governing spec at `docs/specs/2026-10-22-native-stack-design.md:88` explicitly says sharing does not exclude attribute changes. An ACL edit between the sample and the write escapes both checks, and recovery can replace the tighter DACL with the older one.

### consistency: approve

### integration: needs-attention

2. **P2. First-save rollback can retire the journal without reporting the surviving target.** `docs/dev/document-safety.md:110`  
   **Path:** First-save protection verification fails, `RollingBack` becomes durable, and the process dies before moving the new file off `target_name`. The user changes that file’s security before restarting.  
   **Evidence:** traced. Line 88 returns `Mismatch` and requires recovery to report the surviving target. Line 110 consumes that result through its “otherwise” branch, which lists only `temp_name` and retires the journal. At this interruption point the rename already consumed `temp_name`, so the user can receive no path to the file whose protection failed verification.

### quality: approve

### optimization: approve

### source-defect: needs-attention

3. **P1. A crash partway through Step 7 can permanently abandon required protection.** `docs/dev/document-safety.md:88`  
   **Path:** An overwrite must carry both a named stream and a mid-save encryption change. Kill the process after one contract item changes and before the other is applied. No external edit is necessary.  
   **Evidence:** traced. Step 7 at `docs/dev/document-safety.md:40` changes multiple items before it publishes `ContractApplied`. The intermediate digest can differ from both endpoint digests. Lines 88 and 107 then classify the app’s own partial work as `Mismatch` and retire the journal. If encryption was still pending, the new data can remain plaintext with no retry. This contradicts the per-item durability requirement at `docs/specs/2026-10-22-native-stack-design.md:88` and the pending-encryption recovery proof in that spec. Recovery needs durable evidence of intermediate progress to distinguish this crash from an external edit.

### docs-drift: needs-attention

4. **P2. Two recovery branches still describe `Mismatch` as proof of a newcomer.** `docs/dev/document-safety.md:103` and `docs/dev/document-safety.md:112`  
   **Path:** After a commit rename, the process exits before publishing `Committed`. The user changes the committed file’s DACL before restart.  
   **Evidence:** traced. Both branches say “On `Mismatch` (a newcomer occupied `target_name`)”. Line 88 now explicitly includes a security edit on the same file and a partial Step 7 write in `Mismatch`. The original file ID can therefore still match. A caller following either description can incorrectly tell the user another file replaced their revision.

LENS adversarial: findings  
LENS consistency: clean  
LENS integration: findings  
LENS quality: clean  
LENS optimization: clean  
LENS source-defect: findings  
LENS docs-drift: findings  
HIGHEST: P1  
OVERALL: needs-attention

## Round 13: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T14:16:53Z
- Candidate: 5a0b771b95cb01902f2c5ca279b73b592ca2e83b
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 35
- Digest: aa889629e34330e7

### adversarial: needs-attention

1. **P1. Recovery cannot authenticate the item that was in flight.** Path: Crash after Step 7 changes compression and before it publishes the checkpoint. Before recovery, tighten the target DACL while another contract item is still outstanding. Evidence: traced in `docs/dev/document-safety.md:92`. Recovery has the previous digest, but it needs the previous *fields* to compute the expected digest after changing only compression. If it uses the current target fields as instructed, the tightened DACL appears on both sides of the comparison. Recovery accepts external divergence as its own work and can subsequently overwrite the DACL if its bit is unset. Persist the expected post-item digest before the mutation so recovery can verify it independently of the surviving target.

### consistency: needs-attention

2. **P2. The first-save checkpoint requires an absent handle.** Path: Save a new document to an unused name. Evidence: traced in `docs/dev/document-safety.md:39`. Step 6 unconditionally initializes the mask by comparing `temp_handle` with `prev_handle`. On this path `prev_handle` does not exist, as the same row acknowledges. Step 7 branches on first save only after publication. Define the first-save mask and stream count without consulting a previous file.

### integration: needs-attention

3. **P1. A checkpoint after the first named stream can skip every remaining stream.** Path: Replace a document with two named streams, then terminate after the first stream checkpoint becomes durable. Evidence: traced in `docs/dev/document-safety.md:40`. The producer says to “set that bit” after each individual stream. The recovery consumer at `docs/dev/document-safety.md:113` skips every set bit. It can therefore publish `ContractApplied` with the second stream missing, including `Zone.Identifier` if it sorts second. Increment the count after each stream and set bit 4 only after the final stream is durable and verified.

### quality: needs-attention

4. **P2. `RollingBack` has no defined verification baseline.** Path: Interrupt a protection rollback after publishing `RollingBack` and before moving the new file away from the target name. Evidence: traced in `docs/dev/document-safety.md:88`. The verifier defines `baseline_contract` for `Committed`, `TempWritten`, and `PreviousMovedAside`. Both rollback branches invoke it at `docs/dev/document-safety.md:116` and `:118`. On a partially applied contract, the verifier cannot evaluate its documented result conditions. Specify which checkpoint survives the transition, or have rollback recovery inspect and report surviving files without requiring a resumability verdict.

### optimization: needs-attention

5. **P3. Named-stream checkpoint verification scales quadratically in stream count.** `docs/dev/document-safety.md:40` requires a full contract readback after each modified stream. For \(n\) equal-sized streams copied to an initially stream-free target, recomputing the canonical digest from the file visits \(1+2+\dots+n\) stream entries. The design supplies no measured latency target, so this is an operation-count finding only.

### source-defect: approve

### docs-drift: needs-attention

6. **P2. The threat model promises a live-save check that Step 7 omits.** Path: Tighten the target DACL after publication of `Committed` and before a pending owner/DACL write during an ordinary save. Evidence: traced in `docs/dev/document-safety.md:9`, which promises “re-verifying the target contract immediately before any individual item write.” The live sequence at `docs/dev/document-safety.md:40` specifies readback *after* the write. Only the recovery sequence at `docs/dev/document-safety.md:93` specifies the pre-write check. A writer following the live sequence can overwrite a change made well before the documented single-call race window.

LENS adversarial: findings  
LENS consistency: findings  
LENS integration: findings  
LENS quality: findings  
LENS optimization: findings  
LENS source-defect: clean  
LENS docs-drift: findings  
HIGHEST: P1  
OVERALL: needs-attention

## Round 14: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T14:20:21Z
- Candidate: fb918767a1f532862906b3f12def82d596ad1dbd
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 35
- Digest: eb101c2967de36fc

### adversarial: needs-attention

1. **P1. Rollback assumes its destination name is still free.** Path: After Step 6 renames `temp_name` to `target_name`, another process can create a sibling at the now-free `temp_name`. If protection application then fails, Step 7 must roll back. Evidence: traced in `docs/dev/document-safety.md:39` and `docs/dev/document-safety.md:40`. The non-replacing rename back to `temp_name` fails. The next instruction marks the held file for deletion on the assumption that `target_name` is already free. The design handles a collision while restoring the backup, but gives no safe transition for this earlier collision. Branch on the first rename result before disposition or journal retirement.

### consistency: needs-attention

2. **P2. Rollback recovery can identify a missing or replaced backup as the original.** Path: Interrupt rollback before the new revision moves off `target_name`, then move the backup before restarting the app. Evidence: traced in `docs/dev/document-safety.md:119`. A match on the **target** ID and primary-stream hash instructs recovery to tell the user that `backup_name` holds the original. That check establishes nothing about the backup. Verify the backup before identifying it as the original, or report only its observed presence and verification status.

### integration: needs-attention

3. **P1. An interrupted named-stream copy falls outside both recovery checkpoints.** Path: Lose power while Step 7 copies a large named stream, after a prefix reaches disk and before the full stream is durable. Evidence: traced in `docs/dev/document-safety.md:40`, `:93`, and `:95`. The surviving stream matches neither the pre-write digest nor the predicted digest of the complete stream. Recovery classifies its own partial write as external divergence and retires the journal with the target contract incomplete. The pre-write digest fixes the crash *after* a complete mutation. A crash *during* the copy still needs a recoverable transition that preserves external edits.

### quality: approve

### optimization: needs-attention

4. **P3. Caching stream hashes does not establish linear checkpoint cost.** `docs/dev/document-safety.md:40` still requires a canonical whole-contract digest before each stream write. For `n` newly copied streams, rebuilding the digest from cached pairs visits progressively longer lists, totaling `1 + 2 + … + n` entries. Caching avoids rereading stream payloads. The design gives neither an incremental digest construction nor a measured latency target.

### source-defect: needs-attention

5. **P2. A protection-sharing violation can retire the only retry record.** Path: A protection operation fails because another program holds a handle, Step 7 publishes `RollingBack`, and the process exits before moving the weaker target aside. Evidence: traced in `docs/dev/document-safety.md:40` and `:119`. On restart, the target still matches the new revision, so recovery warns once and retires the journal. The governing spec requires the blocked protection to remain pending and retry until the file is protected or the user deletes it (`docs/specs/2026-10-22-native-stack-design.md:94`). Retain a recoverable pending state for this case.

### docs-drift: needs-attention

6. **P2. The rollback heading contradicts its absent-target branch.** Path: Restart after Step 7 has moved the new revision off `target_name` but before it restores the backup. Evidence: traced in `docs/dev/document-safety.md:116`, which says `RollingBack` “never mutates `target_name`”. Two lines later, `docs/dev/document-safety.md:118` requires recovery to restore the backup at that name. Following the heading literally leaves the document missing from its normal path. Limit the promise to an **existing** target.

LENS adversarial: findings  
LENS consistency: findings  
LENS integration: findings  
LENS quality: clean  
LENS optimization: findings  
LENS source-defect: findings  
LENS docs-drift: findings  
HIGHEST: P1  
OVERALL: needs-attention

## Round 15: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T14:24:16Z
- Candidate: de10abff5459d4b93699e16986c3f7cdd269dad6
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 35
- Digest: e80a6abca7b19946

### adversarial: needs-attention

1. **P1. Recovery can overwrite an external edit to a named stream.** Path: Step 7 copies a stream and the app crashes before publishing its post-flush checkpoint. Before restart, another program truncates that stream, leaving its first half intact. Evidence: traced at `docs/dev/document-safety.md:95`. The remaining bytes match a strict prefix of the backup stream, and omitting the stream yields the baseline digest. Both checks pass, so recovery restores bytes the other program removed. The journal authenticates the intended write, but the prefix cannot establish who last wrote it. Recovery needs to preserve the ambiguous edit.

### consistency: needs-attention

2. **P2. Two applicable rules give opposite instructions for retiring the same journal.** Path: Interrupt rollback with the new revision still at `target_name`, then let a sync client change the backup’s metadata before restart. Evidence: traced at `docs/dev/document-safety.md:99` and `docs/dev/document-safety.md:121`. The global `ContractChanged` rule explicitly includes `RollingBack` and retires the journal without opening the target. The state-specific rule inspects the target and retains the journal while the weaker revision remains there. An implementer following the global rule loses the retry record.

### integration: needs-attention

3. **P1. A crash can strand an unprotected document copy under the new rollback filename.** Path: During Step 7 rollback, terminate the process after the rename to `<target_name>.<32-hex>.isotone-rollback` succeeds and before delete-on-close is set. Evidence: traced at `docs/dev/document-safety.md:40` and `docs/dev/document-safety.md:119` through `:120`. The random name is chosen after journal publication. Absent-target recovery checks the recorded `temp_name`, restores the backup when applicable, and retires the journal. It can finish without identifying or reporting the weaker copy. The rollback filename and its recovery disposition need to survive that crash window.

### quality: approve

### optimization: needs-attention

4. **P3. The checkpoint budget has no corresponding acceptance check.** `docs/dev/document-safety.md:40` attributes a `< 1 ms` digest budget for up to 64 streams to `D01 T19 §2`. The cited section at `todo/01-core/TODO-19-foundation-document-safety.md:81` contains no such threshold. Reproduce with `rg -n '1 ms|64 streams' todo/01-core/TODO-19-foundation-document-safety.md`, which returned no matches. The candidate establishes neither a measurement nor a missed latency target.

### source-defect: needs-attention

5. **P1. Releasing a blocking handle never advances `RollingBack` recovery.** Path: A protection operation hits a sharing violation, the app publishes `RollingBack`, and it exits before moving the committed file. Release the competing handle, then restart twice with the files unchanged. Evidence: traced at `docs/dev/document-safety.md:118` through `:121`. Each pass identifies the same file, warns, and leaves it untouched. Neither branch retries protection or verifies that protection has since succeeded. The governing spec requires recovery to complete once the handle is released (`docs/specs/2026-10-22-native-stack-design.md:88`). Retaining the record fixes the one-time warning but leaves the weaker file pending indefinitely.

### docs-drift: needs-attention

6. **P2. The global recovery instructions still describe the superseded retirement behavior.** Path: A recovery implementer follows the shared dispatch rules for a present target and a mismatched backup. Evidence: traced at `docs/dev/document-safety.md:99`. The stale sentence says recovery “stops immediately without opening `target_name`” and “retires the journal.” Line 121 now requires inspecting the target and keeping `RollingBack` pending when the target is the unverified new revision, including when the backup mismatches. Line 99 needs an explicit `RollingBack` exception.

LENS adversarial: findings  
LENS consistency: findings  
LENS integration: findings  
LENS quality: clean  
LENS optimization: findings  
LENS source-defect: findings  
LENS docs-drift: findings  
HIGHEST: P1  
OVERALL: needs-attention

## Round 16: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T14:28:26Z
- Candidate: d3162591f71215bf4b673fb28004197d6dee2f9f
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 31
- Digest: 8f6255217406fcfc

### adversarial: needs-attention

1. **P1. An interrupted stream copy can strand a weaker revision and retire its journal.** Path: An existing document has a `Zone.Identifier` stream. Step 7 runs out of space partway through copying it, and the process exits after publishing `RollingBack` but before moving the new file off the target name. Evidence: traced at `docs/dev/document-safety.md:40`, `:96`, and `:121`. With the original backup intact, recovery verifies the backup, classifies the partial stream as `metadata_diverged`, and retires the journal. The document still has the saved primary bytes and an incomplete protection stream. Preserve the target untouched and keep the record pending for user resolution when recovery cannot distinguish an interrupted write from an external edit.

### consistency: approve

### integration: needs-attention

2. **P2. Retrying a rollback changes its durable state before the retry succeeds.** Path: Recovery opens a verified backup and resumes a `RollingBack` transaction with multiple contract items outstanding. Evidence: traced at `docs/dev/document-safety.md:121`. That branch requires the “exact Step 7 per-item protocol” and says to keep `RollingBack` pending if protection remains blocked. Step 7 at `:40` publishes `Committed` at each completed item. Interrupt the retry after its first checkpoint and the next start dispatches through `:116`, which retires the record on a changed backup. The `RollingBack` handler at `:122` would retain it for the same weaker target. Specify which state the retry publishes and preserve the pending obligation across every checkpoint.

### quality: approve

### optimization: approve

### source-defect: needs-attention

3. **P2. Recovery adds an unsupported way to settle a weaker file.** Path: The previous version is moved after a crash and the user explicitly accepts the surviving weaker target. Evidence: traced at `docs/dev/document-safety.md:122`, which makes acceptance sufficient to end pending recovery. The governing recovery rule at `docs/specs/2026-10-22-native-stack-design.md:94` requires retries until protection completes or the user deletes the weaker file. Following the candidate stops protection retries with the weaker file still in place.

### docs-drift: needs-attention

4. **P2. The retry schedule still directs implementers to wait for another launch.** Path: A competing program releases its handle while Isotone remains open after startup recovery. Evidence: traced at `docs/dev/document-safety.md:121`. The instruction “retrying on next start until protection succeeds” omits the in-session retry required by `docs/specs/2026-10-22-native-stack-design.md:94`, which specifies “at each start and while the app runs.” An implementation following the state-specific instruction can leave the document weaker for the rest of the session.

LENS adversarial: findings  
LENS consistency: clean  
LENS integration: findings  
LENS quality: clean  
LENS optimization: clean  
LENS source-defect: findings  
LENS docs-drift: findings  
HIGHEST: P1  
OVERALL: needs-attention

## Round 17: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T14:32:01Z
- Candidate: 9cc0c74d70ba10aa54165dcce5207bcc3c5129fb
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 29
- Digest: ee81065e9cacbcbe

### adversarial: needs-attention

1. **P1. An in-place edit can retire the journal while the same file still lacks its protections.** Path: Isotone crashes after installing the new revision but before applying the previous file’s restrictive DACL. Another editor writes to the primary stream in place before recovery runs. Evidence: traced through `docs/dev/document-safety.md:96` and `:117`. The volume and file ID still match, but the changed SHA-256 classifies the file as `newcomer_at_target`. Recovery retires the journal, leaving the same file accessible under the weaker DACL. Give a same-record content change its own outcome that preserves the edit and keeps the protection warning pending.

### consistency: approve

### integration: needs-attention

2. **P2. First-save recovery has no failure transition for inherited-protection verification in `Committed`.** Path: A first save crashes after publishing `Committed`. On restart the target matches the authenticated checkpoint, but inherited-protection verification fails again. Evidence: traced at `docs/dev/document-safety.md:114`. `ResumableCommit` leads to “verify inherited folder protection on `target_name`, flush, and retire the journal.” The `Busy` and `Mismatch` branches handle the earlier identity check. Only the sibling `RollingBack` handler at `:120` defines what to do when protection verification itself fails. Require successful verification before retirement and retain the journal with a warning on failure.

### quality: approve

### optimization: approve

### source-defect: needs-attention

3. **P1. The journal can lag the commit rename, causing recovery to abandon a weaker revision.** Path: Power fails after Step 6 installs the new file but before `Committed` becomes durable. A sync client adds a named stream before restart. The new file still has its original primary bytes and file ID, and Step 7 has not applied the displaced document’s protections. Evidence: traced through `docs/dev/document-safety.md:109` and `:111`. Recovery dispatches from `PreviousMovedAside`, identifies `metadata_diverged`, reports the files, and retires the journal. The pending rule at `:96` covers only `Committed` and `RollingBack`. The governing rule at `docs/specs/2026-10-22-native-stack-design.md:94` requires retention until the protection completes or the user deletes the weaker file. Apply that rule when the live file proves the rename completed, including the equivalent `TempWritten` branch at `docs/dev/document-safety.md:107`.

### docs-drift: approve

LENS adversarial: findings  
LENS consistency: clean  
LENS integration: findings  
LENS quality: clean  
LENS optimization: clean  
LENS source-defect: findings  
LENS docs-drift: clean  
HIGHEST: P1  
OVERALL: needs-attention

## Round 18: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T14:35:31Z
- Candidate: af06af81d40a0b58617851ecae177b8fc5e3d82c
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 29
- Digest: 5966f493dea00d5b

### adversarial: needs-attention

1. **P1. An in-place edit still suppresses the protection warning when the filesystem supplies no file ID.** Path: Save to an ACL-capable share that does not expose a 128-bit file ID, interrupt the save after the commit rename and before protection completes, then edit the target in place before recovery. Evidence: traced. `docs/dev/document-safety.md:36` captures the ID only where supported. At `docs/dev/document-safety.md:90`, the empty ID makes `id_matches` false and the edit makes `hash_matches` false. Recovery classifies the target as `newcomer_at_target`, and `docs/dev/document-safety.md:96` retires the journal. The same weaker file survives with no further warning. An unavailable ID and changed bytes establish uncertain ownership. That outcome needs to preserve the edit and keep the warning pending.

### consistency: needs-attention

2. **P2. Two identity rules give opposite answers for a replacement with identical bytes.** Path: After an interrupted save on local NTFS, a user restores a byte-identical copy at the target name and moves the backup out of the directory before reopening Isotone. Evidence: traced. `docs/dev/document-safety.md:90` classifies the different file ID as `newcomer_at_target` even when the hash matches. The missing-backup handlers at `docs/dev/document-safety.md:116` and `docs/dev/document-safety.md:124` use ID match **or** hash match, so they identify the replacement as Isotone’s weaker file and repeatedly warn until the user deletes it. Use the same classification in both handlers and give a known ID mismatch precedence over equal bytes.

### integration: approve

### quality: approve

### optimization: approve

### source-defect: needs-attention

Finding 1 violates the retirement condition at `docs/specs/2026-10-22-native-stack-design.md:94`. The trace reaches retirement with the weaker file still present and protection incomplete.

### docs-drift: approve

LENS adversarial: findings  
LENS consistency: findings  
LENS integration: clean  
LENS quality: clean  
LENS optimization: clean  
LENS source-defect: findings  
LENS docs-drift: clean  
HIGHEST: P1  
OVERALL: needs-attention

## Round 19: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T14:39:10Z
- Candidate: 5051114cef7434deacd57626a1fd8ac8095571b1
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 27
- Digest: cc2dd89adb8f8a10

### adversarial: approve

### consistency: needs-attention

1. **P2. The missing-backup handlers can tell a user to delete a fully protected document.** Path: On NTFS, interrupt Step 7 after the final protection is durable but before `ContractApplied` is published. Move the backup aside before restarting. Evidence: traced. At `docs/dev/document-safety.md:96`, the target qualifies as `AlreadyComplete` because its current contract matches the authenticated `prev_contract_sha256`. But `docs/dev/document-safety.md:121` branches on the missing backup first. The matching target ID then keeps the journal pending and warns until the user deletes the supposedly weaker file. Line 129 repeats this decision for `RollingBack`. Check `AlreadyComplete` on the held target before issuing the warning. That check needs no backup and writes no metadata.

### integration: approve

### quality: approve

### optimization: approve

### source-defect: needs-attention

2. **P2. The ownership predicate treats a file ID that changes on rename as proof of replacement.** Path: Save to a FAT volume that supplies a file ID, using a target name long enough for the commit rename to change that ID. Interrupt the save immediately after the rename and restart. Evidence: traced. `docs/dev/document-safety.md:36` captures the ID before the rename wherever supported. Lines 91 and 93 classify a different ID at the destination as `newcomer_at_target` even when the bytes match. Line 116 then retires the journal and reports the app’s own committed file as a newcomer. The governing spec explicitly identifies this FAT behavior at `docs/specs/2026-10-22-native-stack-design.md:88` and requires this exact long-name case at line 95. Give an ID mismatch precedence only where the ID is stable across the rename.

### docs-drift: approve

LENS adversarial: clean  
LENS consistency: findings  
LENS integration: clean  
LENS quality: clean  
LENS optimization: clean  
LENS source-defect: findings  
LENS docs-drift: clean  
HIGHEST: P2  
OVERALL: needs-attention

## Round 20: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T14:42:24Z
- Candidate: 4b845880bf80611afb005ca87696a8945ede8956
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 27
- Digest: 3754cd5d76167a12

### adversarial: approve

### consistency: needs-attention

1. **P2. Recovery can still tell the user to delete a fully protected document after an in-place edit.** Path: On local NTFS, interrupt the save after Step 7 finishes but before `ContractApplied` is published. Move the backup aside, then edit the target’s primary stream in place, preserving its file ID and protected metadata. Evidence: traced. The missing-backup handler now calls Target Identity Verification, but the changed primary hash returns `same_or_uncertain_record_diverged` at `docs/dev/document-safety.md:94` before the contract comparison at line 96. Line 121 consequently keeps warning until the user deletes the file containing their later edit. For a proven matching local file ID, check whether the full protection contract already matches before issuing that warning. Preserve the edited bytes throughout.

### integration: approve

### quality: approve

### optimization: approve

### source-defect: approve

### docs-drift: needs-attention

2. **P2. Backup Verification still instructs its caller to retire the journal on every backup mismatch.** Path: Interrupt Step 7 with protections incomplete, modify the backup’s primary stream, and restart with the original committed target still present. Evidence: traced. `docs/dev/document-safety.md:85` says “If (a) or (b) fails, return `Mismatch` (refuse to move or copy, report all surviving files untouched, retire the journal).” On that same input, line 121 requires the journal to remain pending because the target is still weaker. Implementing line 85 literally loses the warning and retries required by `docs/specs/2026-10-22-native-stack-design.md:94`. Make backup verification return its result and leave retirement to the state handler.

LENS adversarial: clean  
LENS consistency: findings  
LENS integration: clean  
LENS quality: clean  
LENS optimization: clean  
LENS source-defect: clean  
LENS docs-drift: findings  
HIGHEST: P2  
OVERALL: needs-attention

## Round 21: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T14:47:35Z
- Candidate: ddec867a325e373b9fb7c0035929611817102ed1
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 25
- Digest: e31a3b91000f3f89

### adversarial: approve

### consistency: needs-attention

1. **P2. Recovery can still warn the user to delete a fully protected, edited document on an ACL-capable network share.** Path: Save an existing document on an SMB share, interrupt the save after Step 7 finishes but before `ContractApplied` is published, then edit the target’s primary stream in place while preserving its metadata. Evidence: traced. `docs/dev/document-safety.md:92` makes `id_matches` false on the share. The edit makes `hash_matches` false, so line 94 skips the full contract comparison and line 95 returns `same_or_uncertain_record_diverged`. With the backup moved aside, line 121 keeps warning until the user deletes the file containing the later edit. Compare the current protection contract before issuing that warning. Exact contract equality establishes that the file already has the required protections without authorizing a metadata write or asserting file ownership.

### integration: approve

### quality: approve

### optimization: approve

### source-defect: approve

### docs-drift: approve

LENS adversarial: clean  
LENS consistency: findings  
LENS integration: clean  
LENS quality: clean  
LENS optimization: clean  
LENS source-defect: clean  
LENS docs-drift: clean  
HIGHEST: P2  
OVERALL: needs-attention

## Round 22: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T14:50:27Z
- Candidate: 8faed36943f672a30f08756f1c3670dae618b5fb
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 29
- Digest: 8beb68a356352002

### adversarial: approve

### consistency: needs-attention

1. **P2. Two rules give different outcomes for a known replacement file.** Path: After an interrupted local NTFS save, a backup utility restores a different file record at the target path with the original metadata intact. The save backup is missing. Evidence: traced. `docs/dev/document-safety.md:87` says to retire cleanly as `AlreadyComplete` whenever the contract digest matches. Lines 91-94 instead classify the different local file ID as `newcomer_at_target` before testing the digest. Following line 87 skips the report that tells the user a replacement occupies the path. Have line 87 use the verifier’s returned classification instead of restating a partial predicate.

### integration: needs-attention

2. **P2. A busy backup prevents recovery from recognizing a fully protected target.** Path: On an ACL-capable share, interrupt a save after the final protection flush but before `ContractApplied` is published. Leave the target accessible and open the previous version with sharing that blocks backup verification. Evidence: traced. `docs/dev/document-safety.md:85` returns `Busy` and requires a warning and retry. The `RollingBack` handler at line 127 takes that exit before reaching the target check at line 94. Recovery therefore keeps warning for as long as the backup stays open, even though it can verify completion from the target alone. On backup `Busy`, allow the read-only target completion check and retain the journal if that check cannot establish completion.

### quality: needs-attention

3. **P3. The decision procedure retains an unused predicate.** `docs/dev/document-safety.md:92` defines `id_matches`. Trace lines 93-96 after removing that definition. No return value changes because the only remaining mention there is explanatory prose. Remove the definition and describe the same-record example directly.

### optimization: approve

### source-defect: approve

### docs-drift: approve

LENS adversarial: clean  
LENS consistency: findings  
LENS integration: findings  
LENS quality: findings  
LENS optimization: clean  
LENS source-defect: clean  
LENS docs-drift: clean  
HIGHEST: P2  
OVERALL: needs-attention

## Round 23: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T14:53:47Z
- Candidate: 9b35f746c37fe789c7e9504c5d25a635bcec50dd
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 29
- Digest: 67c9ea88295dea89

### adversarial: needs-attention

1. **P2. Recovery has no `RollingBack` outcome when both the target and backup are absent.** Path: After an interrupted overwrite, the user moves the surviving backup elsewhere while the target name is empty. Evidence: traced. At `docs/dev/document-safety.md:127`, the absent-target branch requires an existing backup. At `docs/dev/document-safety.md:128`, the next branch requires an existing target. With `is_first_save == false` and both names absent, neither branch runs. Recovery has no instruction to report a surviving rollback or temporary file, or to dispose of the journal. The equivalent `Committed` case explicitly reports survivors and retires at `docs/dev/document-safety.md:124`.

### consistency: needs-attention

2. **P2. A proven replacement file triggers repeated warnings solely because the backup is open.** Path: After an interrupted NTFS save, a sync client replaces the target with a different file record, and another process holds the backup open with incompatible sharing. Evidence: traced. `docs/dev/document-safety.md:93` classifies the target as `newcomer_at_target` from its different stable ID. The busy-backup handlers at `docs/dev/document-safety.md:121` and `docs/dev/document-safety.md:129` discard that classification and retain the journal on every retry. The adjacent handlers retire for that same newcomer whether the backup is missing or verified. Honor the established newcomer verdict, report the open backup, and retire without touching either file.

### integration: approve

### quality: approve

### optimization: advisory

3. **P3. The busy-backup retry requests a full verdict when it uses only the completion result.** At `docs/dev/document-safety.md:129`, leave the backup locked and the target contract incomplete on an ACL-capable share. Once the completion digest differs, item 4 at `docs/dev/document-safety.md:95` still distinguishes a primary-stream mismatch from a resumable commit. That can require hashing the entire document on each retry, although both outcomes take the same pending branch. A completion check can stop at the differing contract digest on this path. The I/O follows from the decision procedure. No elapsed-time target was measured.

### source-defect: approve

### docs-drift: approve

LENS adversarial: findings  
LENS consistency: findings  
LENS integration: clean  
LENS quality: clean  
LENS optimization: findings  
LENS source-defect: clean  
LENS docs-drift: clean  
HIGHEST: P2  
OVERALL: needs-attention

## Round 24: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T14:57:30Z
- Candidate: 341d8c0c7d08a73be7f0dccaf15e4cc16a1ef605
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 27
- Digest: 4243865d8eb516c0

### adversarial: needs-attention

1. **P1** `docs/dev/document-safety.md:90` leaves an access-denied target open without a recovery verdict. **Path:** After a crash during Step 7, a user or sync client tightens the committed file’s DACL so the recovering process cannot read it. **Evidence:** Traced. Line 90 maps a sharing violation to `Busy`. An access denial supplies neither that error nor a handle for the identity and digest checks at lines 91–95. The state handler therefore has no prescribed outcome that retains the journal and warns the user. Specify that recovery preserves the files, retains the record, and reports the access failure. The same gap exists for the backup open at line 85.

### consistency: approve

### integration: approve

### quality: needs-attention

2. **P3** `docs/dev/document-safety.md:87` defines the full no-verified-backup dispatch, then lines 124 and 131 repeat its outcomes for `Committed` and `RollingBack`. Reproduce by tracing a missing backup and a `PendingIncomplete` target through either handler. Each independently specifies the same preservation, warning, and retry decision. Keep that decision in item 3 and have each handler name the journal state it retains.

### optimization: approve

### source-defect: approve

### docs-drift: approve

LENS adversarial: findings  
LENS consistency: clean  
LENS integration: clean  
LENS quality: findings  
LENS optimization: clean  
LENS source-defect: clean  
LENS docs-drift: clean  
HIGHEST: P1  
OVERALL: needs-attention

## Round 25: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T15:01:46Z
- Candidate: 20fe901bea4c506aed04fbf1e4a9a0777b82b51f
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 27
- Digest: bac51b88af6120f3

### adversarial: needs-attention

1. **P2** `docs/dev/document-safety.md:90` leaves recovery undefined when the target disappears between the existence check and the open. **Path:** After a crash, a user deletes the weaker target while recovery is starting, an action the contract explicitly supports. **Evidence:** Traced. At line 118, let the `PreviousMovedAside` handler observe an existing target, then delete it before item 4 opens it. The open returns `FILE_NOT_FOUND`, which line 90 explicitly excludes from `Blocked` and assigns no other verdict. The handler has already passed the restore branch at line 116. Specify that a missing result from the actual open dispatches to the absent-target handler, retaining its non-replacing rename.

### consistency: needs-attention

2. **P2** `docs/dev/document-safety.md:104` requires an inaccurate warning for some `PendingIncomplete` results. **Path:** After an interrupted save, a user moves the backup out of the directory while the target still lacks a required protection. **Evidence:** Traced. Line 95 returns `PendingIncomplete` for a missing backup. Line 104 then requires an exact failure reason drawn from `currently open`, `access denied`, or `I/O error`. None describes the observed condition. The same conflict applies to `ContractChanged`. Carry the backup’s observed status into the warning and reserve the three I/O reasons for `Blocked`.

### integration: approve

### quality: approve

### optimization: approve

### source-defect: approve

### docs-drift: approve

LENS adversarial: findings  
LENS consistency: findings  
LENS integration: clean  
LENS quality: clean  
LENS optimization: clean  
LENS source-defect: clean  
LENS docs-drift: clean  
HIGHEST: P2  
OVERALL: needs-attention

## Round 26: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T15:05:13Z
- Candidate: f6bdfb30b99c6c6c27ddd77107463a95e3b15edc
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 27
- Digest: 0b6320e52710cb0c

### adversarial: needs-attention

1. **P2** `docs/dev/document-safety.md:116` leaves recovery undefined if the target name becomes occupied during restoration. **Path:** After a crash leaves the original at `backup_name`, a sync client recreates `target_name` between recovery’s open and its restore rename. **Evidence:** traced. Line 104 dispatches `Absent` to the restore branch. Line 116 requires a non-replacing rename, followed by a directory flush and journal retirement. The rename correctly refuses the collision, but the branch gives no disposition for that result. Specify that recovery keeps the backup and reopens the target for classification before deciding whether to retire the journal. The same race applies when line 124 dispatches with a verified backup handle already held.

### consistency: approve

### integration: approve

### quality: approve

### optimization: approve

### source-defect: approve

### docs-drift: needs-attention

2. **P2** `docs/dev/document-safety.md:111` still says “no Backup Verification or Target Identity Verification needed.” **Path:** Recovery reads a `TempWritten` journal after a crash before Step 5, when the original still occupies `target_name` and no backup has been created. **Evidence:** traced. Line 85 makes the backup verifier’s direct open the source of the `Absent` verdict, and line 104 forbids a separate existence probe. Line 111 tells the implementer to skip the operation that establishes its branch condition. Make this branch consume Backup Verification’s `Absent` result and state that only Target Identity Verification can be skipped.

LENS adversarial: findings  
LENS consistency: clean  
LENS integration: clean  
LENS quality: clean  
LENS optimization: clean  
LENS source-defect: clean  
LENS docs-drift: findings  
HIGHEST: P2  
OVERALL: needs-attention

## Round 27: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T15:07:29Z
- Candidate: 971b11ee7d281ebd88b558a928c205198812f5fe
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 27
- Digest: b6b4dd327297ecdc

### adversarial: needs-attention

1. **P2** `docs/dev/document-safety.md:111` treats an absent backup as proof that Step 5 never moved the original. **Path:** An overwrite moves the original to `backup_name`, the process crashes before advancing the `TempWritten` journal, and a user moves the backup elsewhere before restart. **Evidence:** traced through `docs/dev/document-safety.md:110-112`. Recovery observes the same `Absent` result it would see before Step 5, skips target verification, lists the temp, and retires the journal even though the document name is empty. The contract should distinguish an observed missing backup from a known untouched target and explicitly report when both names are missing.

### consistency: approve

### integration: approve

### quality: needs-attention

2. **P3** `docs/dev/document-safety.md:86` leaves the parenthesis beginning “opening `target_name`” unclosed. Read the collision rule through “any other error”: the second failure branch starts while the collision explanation is still open. Split the collision, second `Absent`, and other-error outcomes into separate sentences so each retry condition has a clear scope.

### optimization: approve

### source-defect: approve

### docs-drift: approve

LENS adversarial: findings  
LENS consistency: clean  
LENS integration: clean  
LENS quality: findings  
LENS optimization: clean  
LENS source-defect: clean  
LENS docs-drift: clean  
HIGHEST: P2  
OVERALL: needs-attention

## Round 28: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T15:10:05Z
- Candidate: 3b33296b68f4f6660c670ffb94d454ac8390e8d2
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 25
- Digest: 548fea30c4f1b28b

### adversarial: needs-attention

1. **P2** `docs/dev/document-safety.md:111` can retire a recovery journal while the saved file still has weaker protections. **Path:** A user saves byte-identical content over a restricted document on an ACL-capable network share. Recovery encounters the case line 111 explicitly anticipates: the replacement reached the target name, the surviving journal says `TempWritten`, and the backup is gone. **Evidence:** traced. Line 91 excludes network shares from stable record-ID comparisons. At line 111, the replacement therefore passes the “untouched original” check solely because its primary-stream hash equals `actual_previous_sha256`. Recovery retires cleanly without checking its protections. When the old and new hashes both match and record identity is unavailable, check the target’s contract before retirement and retain the journal if protection is incomplete.

### consistency: approve

### integration: approve

### quality: approve

### optimization: approve

### source-defect: approve

### docs-drift: approve

LENS adversarial: findings  
LENS consistency: clean  
LENS integration: clean  
LENS quality: clean  
LENS optimization: clean  
LENS source-defect: clean  
LENS docs-drift: clean  
HIGHEST: P2  
OVERALL: needs-attention

## Round 29: astra (`gpt-6.2-astra` via `codex`)

- Writer: agy
- Run: 2026-11-30T15:12:16Z
- Candidate: 64b9268b4f7d6ceef137710db327381a216b0fc5
- Effort: low
- Lenses: adversarial, consistency, integration, quality, optimization, source-defect, docs-drift
- Lines: 25
- Digest: a3fbb320910c1895

### adversarial: approve

### consistency: approve

### integration: approve

### quality: needs-attention

1. **P3** `docs/dev/document-safety.md:111` overstates what the file ID proves when it says “Step 5 never ran.” To reproduce, interrupt a local NTFS save after Step 5 moves the original to `backup_name` but before the journal advances from `TempWritten`. Move the backup back to `target_name` before recovery. The backup name is absent and the volume and file IDs match, yet Step 5 did run. Describe the observable condition as “the original record is currently at `target_name`.” The retirement decision can stay as written.

### optimization: approve

### source-defect: approve

### docs-drift: approve

LENS adversarial: clean  
LENS consistency: clean  
LENS integration: clean  
LENS quality: findings  
LENS optimization: clean  
LENS source-defect: clean  
LENS docs-drift: clean  
HIGHEST: P3  
OVERALL: needs-attention
