# Document Safety -- The Save Sequence, Journal, and Recovery Contract

Authoritative design for `isotone::core::Save` and `isotone::core::read_document` (`D01 T19 §1`). Implements the seven invariants and proofs of [`docs/specs/2026-10-22-native-stack-design.md`](../specs/2026-10-22-native-stack-design.md) ("Document safety") and carries forward every starting requirement established in [`docs/reviews/independent/2026-10-22-native-stack-spec.md`](../reviews/independent/2026-10-22-native-stack-spec.md) (rounds 3 to 10).

## 1. Failure Model and Threat Boundary

The process can terminate at any instruction (`TerminateProcess`, crash, or power loss) with no crash handler running. Recovery never depends on in-process cleanup.

The protection boundary is the Windows user account: another process running as the same user can open this process and read its memory. A restriction narrower than the account (such as a logon-session DACL) is carried on the document file itself by the file identity contract (`D01 T19 §2`), but cannot be enforced against another session of the same account by in-process memory or user-scoped DPAPI. Guarantees apply to live files on the filesystem; freed clusters and remapped SSD blocks after deletion are outside application control and are protected by full-volume encryption such as BitLocker (stated in the user guides).

Durability guarantees are stated for local NTFS and ReFS volumes (power-loss fault harness in `D01 T19 §6`). On FAT, exFAT, and network shares, the same sequence runs and every audit log entry sets `weaker_rename_durability: true`.

## 2. Baseline Hashing on Read (`read_document`)

Every document read passes through `isotone::core::read_document(path)` (streaming read with Windows CNG `BCRYPT_SHA256_ALGORITHM`), returning `DocumentReadResult { bytes, sha256 }` without holding any lock after the read closes. Callers keep `sha256` as their last-known on-disk baseline and pass it as `SaveRequest::expected_previous_sha256` on subsequent saves. Callers advance their baseline only when `Save` returns a committed outcome (`Completed`, `CompletedWithForeignBackup`, or `CompletedPendingCleanup`); a failed, refused, superseded, or `ConflictTargetOccupied` save leaves the caller's baseline unchanged.

## 3. Per-Target Serialization Queue

`isotone::core::Save` serializes saves per canonical target path in edit order (Invariant 4). Each call submits an immutable `SaveRequest` capturing `target`, `bytes` (immutable copy of the revision's serialized bytes), `edit_counter`, and `expected_previous_sha256` (absent for a first save to an absent name).

When a save for `target` is already running, newer callers enqueue their immutable `SaveRequest` and wait. If a third request arrives while a second is still waiting (not yet started), the waiting second request is superseded immediately and returns `SaveOutcome::Superseded` (so it never marks its edits saved and never writes stale bytes), while the newest waiting request runs next once the active save finishes.

## 4. Step-by-Step Save Sequence

No lock is held on an open document between saves, so external editors, sync clients, and indexers remain unblocked (round 5). `ReplaceFileW` is never used (round 3). Every file removal or rename acts only through a handle opened and held with `FILE_SHARE_READ` (no write, rename, or delete sharing) from creation or before movement (Invariant 3, rounds 4 and 5).

| Step | Action | Durability Barrier | Journal State Written | Invariants |
| :---: | ------ | ------------------ | --------------------- | ---------- |
| 0 | Acquire per-target serializer slot; inspect volume filesystem type (`weaker_rename_durability` for FAT/exFAT/remote); generate 128-bit CNG random suffixes (`BCryptGenRandom`) for `temp_path` (`<name>.<rand>.isotone-tmp`), `backup_path` (`<name>.<rand>.isotone-prev`), and `journal_path` (`<name>.<rand>.isotone-save-journal`). | -- | -- | 3, 4 |
| 1 | Inspect target existence (`is_first_save` if absent). If target exists, open `prev_handle` with `FILE_READ_DATA | DELETE | READ_CONTROL | SYNCHRONIZE` and `FILE_SHARE_READ` only (fails before commit if another process holds target for writing, Invariant 5), read and stream-hash target with CNG SHA-256 while held (`actual_prev_sha256`), and snapshot its security descriptor for temp derivation (`§2` extends this to full EFS/integrity/streams preflight). | -- | -- | 2, 3, 5 |
| 2 | Persist the initial journal record atomically (`CREATE_NEW` + write + `FlushFileBuffers` + parent-directory flush) containing ALL participating random filenames (`target`, `temp_path`, `backup_path`), `is_first_save`, `expected_previous_sha256`, `actual_prev_sha256`, `edit_counter`, and `state = "Prepared"`. Any journal write failure aborts before creating or moving any file (Invariant 5). | Journal file + dir flush | `Prepared` | 1, 5, 6 |
| 3 | Create `temp_path` via `CreateFileW` with `CREATE_NEW`, `GENERIC_WRITE | DELETE | SYNCHRONIZE`, `FILE_SHARE_READ` only, and security descriptor derived from `prev_handle` (or folder inheritance on a first save, round 9). Hold `temp_handle` continuously until commit/rollback. | -- | -- | 2, 3 |
| 4 | Write all document bytes to `temp_handle` while computing CNG SHA-256 (`new_sha256`), tracking exact `bytes_written`. Call `FlushFileBuffers(temp_handle)`. Update journal atomically to `TempWritten` (recording `new_sha256` and `bytes_written`) and flush journal. On any write/flush/journal failure: mark `temp_handle` delete-on-close via `SetFileInformationByHandle(FileDispositionInfo)`, close handles, retire journal, and throw `Error` (target untouched; absent on failed first save). | Temp file flush + journal flush | `TempWritten` | 1, 2, 5, 6 |
| 5 | If `!is_first_save`, move the held previous version aside via `SetFileInformationByHandle(prev_handle, FileRenameInfo)` to `backup_path` with `ReplaceIfExists = FALSE`. Flush parent directory handle. Update journal atomically to `PreviousMovedAside` and flush journal. On rename failure: delete `temp_handle` via `FileDispositionInfo`, retire journal, and throw `Error` (target untouched). | Dir flush + journal flush | `PreviousMovedAside` | 1, 3, 5, 6 |
| 6 | Commit the new version by renaming `temp_handle` to `target` via `SetFileInformationByHandle(temp_handle, FileRenameInfo)` with `ReplaceIfExists = FALSE`. Flush parent directory handle. **Conflict 2 (`ConflictTargetOccupied`):** if rename fails because another program created a file at `target` between Step 5 and Step 6 (`ERROR_ALREADY_EXISTS` / `ERROR_FILE_EXISTS`), do NOT overwrite the newcomer; leave `target` untouched, keep `backup_path` (if `!is_first_save`) and `temp_path` on disk, update journal to `ConflictTargetOccupied` (flushed), release handles without deleting anything, log one audit event, and return `SaveOutcome::ConflictTargetOccupied` naming `previous_version_path`, `target_path`, and `new_data_path`. On any other rename error (when `target` is still free): restore `prev_handle` back to `target` (`ReplaceIfExists = FALSE`), delete `temp_handle` via `FileDispositionInfo`, retire journal, and throw `Error`. | Dir flush + journal flush | `Committed` (or `ConflictTargetOccupied`) | 1, 3, 5, 6 |
| 7 | Apply remaining file identity contract items from `prev_handle` to `temp_handle` (`D01 T19 §2`: owner, DACL, mandatory integrity label, resource attributes, creation time, attributes, compression, EFS users, named streams), flush `temp_handle`, and read back. Update journal to `ContractApplied` and flush journal. **Invariant 7 rollback:** if a post-commit protection step cannot complete safely, restore `prev_handle` to `target` (`ReplaceIfExists = FALSE`, falling back to `ConflictTargetOccupied` if occupied), delete `temp_handle` through the held handle via `FileDispositionInfo` (never leaving a weaker copy of new data), retire journal, and throw `Error`. (`§1` provides the `ApplyContract` seam and rollback path; `§2` populates every NTFS contract item.) | Target flush + journal flush | `ContractApplied` | 2, 6, 7 |
| 8 | Evaluate displaced version against `expected_previous_sha256` (Conflict 1). **If `is_first_save`:** skip release. **If `expected_previous_sha256` is present and `actual_prev_sha256 != expected_previous_sha256`:** keep `backup_path` as a preserved conflict copy (never delete it), close `prev_handle`, record `conflict_backup_path = backup_path`, update journal to `PreviousReleased` (`foreign_backup_kept: true`), and return `SaveOutcome::CompletedWithForeignBackup`. **Otherwise (normal save):** delete `prev_handle` through the held handle via `SetFileInformationByHandle(FileDispositionInfo)` (plus full stream ownership verification in `§2`), close `prev_handle`, flush parent directory, and update journal to `PreviousReleased`. | Dir flush + journal flush | `PreviousReleased` | 3, 6 |
| 9 | Close `temp_handle` and retire the journal file. **Pending cleanup:** if a post-commit cleanup step (deleting `prev_handle` in Step 8 or retiring the journal in Step 9) fails after Step 7 is durable, update/keep the journal in `PendingCleanup` (flushed) for `D01 T19 §5` recovery, log one audit event, and return `SaveOutcome::CompletedPendingCleanup` (the edit is durably saved). | Journal removal / dir flush | `Retired` (or `PendingCleanup`) | 1, 6 |
| 10 | Emit exactly one structured `isotone::core::Log` audit event (`Saved document {target}: {outcome}` with fields `target`, `outcome`, `bytes_written`, `weaker_rename_durability`, `edit_counter`, and optional `conflict_path`). | -- | -- | 1..7 |

## 5. Journal Schema and Recovery Contract (`D01 T19 §5`)

Each save journal is a UTF-8 JSON file (`schema_version: 1`) stored beside the target and written atomically via temp+flush+rename (`isotone::core::AtomicFile` or dedicated atomic journal write with `FlushFileBuffers` + directory flush). It stores paths, hashes, and counters -- never document content:

```json
{
  "schema_version": 1,
  "target": "D:\\docs\\art.stilus",
  "temp_path": "D:\\docs\\art.stilus.<hex>.isotone-tmp",
  "backup_path": "D:\\docs\\art.stilus.<hex>.isotone-prev",
  "is_first_save": false,
  "edit_counter": 42,
  "bytes_written": 1048576,
  "expected_previous_sha256": "<64-hex-or-empty>",
  "actual_prev_sha256": "<64-hex-or-empty>",
  "new_sha256": "<64-hex-or-empty>",
  "weaker_rename_durability": false,
  "foreign_backup_kept": false,
  "state": "Committed"
}
```

Recovery (`D01 T19 §5`) holds no pre-crash handles and therefore **never deletes or overwrites any file** (Invariant 3, round 6). For each non-retired journal left on disk:

- `Prepared` or `TempWritten`: commit never occurred; target still holds the previous version (or is absent for a first save). List any leftover `temp_path` for the user and retire the journal once reported.
- `PreviousMovedAside`: target was moved to `backup_path` and `temp_path` was not installed yet. Restore `backup_path` to `target` with `ReplaceIfExists = FALSE` (if `target` is occupied by a newcomer, keep all three and report); list leftover `temp_path`.
- `Committed`: new version is at `target` and `backup_path` still holds the displaced version. Finish applying the file identity contract from `backup_path` to `target` (`D01 T19 §2`), flush, and keep `backup_path` listed for the user. If another process holds `target` open and blocks protection, keep the journal pending and warn the user (Invariant 2/7 pending exception, round 8).
- `ContractApplied`, `PreviousReleased`, or `PendingCleanup`: new version and its protections are already durable at `target`; list any leftover `backup_path` for the user and retire the journal without needing a released file (round 8).
- `ConflictTargetOccupied`: list `backup_path`, `target`, and `temp_path` for the user and retire once reported.

## 6. Starting Requirements Traceability (Spec Review Rounds 3 to 10)

- **Round 3 (new-file replace race, recovery checkpoint retirement, scratch encryption):** Step 6 uses `ReplaceIfExists = FALSE` for both first and existing saves; checkpoint retirement and secondary-copy encryption are owned by `D01 T19 §3` and `§4`.
- **Round 4 (recovery overwrite, portable FAT/exFAT ACLs, conditional replace):** Recovery restores only into a free name (`ReplaceIfExists = FALSE`); FAT/exFAT/network sets `weaker_rename_durability: true`; holding `prev_handle` with `FILE_SHARE_READ` prevents concurrent replacement before Step 5.
- **Round 5 (lock handoff, journal before temp ID, Albumen external editor, FAT file IDs):** No lock is held between saves; journal records random names (not file IDs) before Step 3; ownership is by held handle + CNG SHA-256, never file IDs or timestamps.
- **Round 6 (foreign temp deletion, conflict vs invariant 1/5, concurrent DACL tightening):** Recovery deletes nothing; Conflict 1 and Conflict 2 have explicit outcomes; Step 3 derives temp protection from `prev_handle` and Step 7 binds the full contract to the displaced version.
- **Round 7 (recovery before contract transfer, in-place external overwrite, mid-save encryption):** Step 8 never releases `prev_handle` before Step 7 is durable; external in-place overwrite before Step 1 is documented as unpreventable; mid-save encryption is applied in Step 7 or rolled back under Invariant 7.
- **Round 8 (durability before backup deletion, distinct conflict outcomes, replayable post-release recovery, EncryptFileW rollback, logon-session DACL):** Every state has a flush barrier before journal advance; `PreviousReleased` is replayable without `backup_path`; failed post-commit protection rolls back via held handles; Step 3 derives protection from target rather than a fixed account-wide ACL.
- **Round 9 (rollback deletes weaker new file, first-save absent target, NTFS+ReFS proofs, threat boundary):** Step 7 rollback deletes `temp_handle` via `FileDispositionInfo`; `is_first_save` is explicit in every step; NTFS/ReFS power-loss harness is owned by `D01 T19 §6`.
- **Round 10 (named streams ownership, freed-cluster boundary):** Full named-stream enumeration (`FindFirstStreamW`) is owned by `D01 T19 §2`; freed-cluster scope is stated in Section 1.

## 7. Ownership Boundaries and Impossible SDK Seam

- **File identity contract (`D01 T19 §2`):** owner, full DACL, mandatory integrity label, resource attributes, creation time, compression, EFS users, and named data streams (`FindFirstStreamW`).
- **Encrypted secondary copies and checkpoints (`D01 T19 §3`, `§4`):** AES-GCM via CNG and DPAPI-wrapped keys.
- **External-change folder watcher and recovery UI (`D01 T19 §5`, `§6`):** `ReadDirectoryChangesW` folder watcher, reload/keep-editing user offer, and `ExternalSaveOfferedReload` proof, plus the NTFS/ReFS power-loss fault harness (`§6`).
- **Impossible SDK `base` seam (`D01 T28 §1`):** `D01 T19 §1` implements `save.cpp` on the Windows developer foundation (`KERNEL32.dll`, `ADVAPI32.dll`, `BCRYPT.dll`). All OS primitives it uses (exclusive `CREATE_NEW` with security descriptor derivation, `FILE_SHARE_READ`-only held handles, non-replacing handle rename, handle `FileDispositionInfo` delete-on-close, file and parent-directory flush, streaming SHA-256, and volume durability query) have been requested from `impossible/apps` via Heliograph (`1796044569697899-d99c22`, key `sdk-need-isotone-base-save`), and `D01 T28 §1` moves `native/core/src/save.cpp` onto the SDK's `base` part alongside `atomic_file.cpp` once `D00 T08 §2` lands.
