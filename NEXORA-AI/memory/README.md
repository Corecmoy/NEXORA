# NEXORA long-term memory

## User controls

- `/memory` — view memory status and controls.
- `/memory` → **Enable memory** — explicit consent to use saved notes.
- `/remember <note>` — explicitly save one note. It is rejected while memory is disabled.
- `/memory` → **Show saved** — list saved notes and their IDs.
- `/forget <id>` — delete one note.
- `/memory` → **Disable memory** — stop using saved notes without deleting them.
- `/memory` → **Delete all memory** — asks for confirmation before deleting all notes.

## Privacy and behavior

- Memory is disabled by default and requires an explicit button press.
- NEXORA does not store full chat transcripts in this feature.
- Only user-submitted `/remember` notes are stored; there is no automatic extraction from conversation.
- Each note is limited to 500 characters; up to 40 notes per Telegram account.
- The model receives at most the 12 most recently updated notes, only while consent is enabled.
- Passwords, API keys, payment card patterns, phone numbers, email addresses, access codes, and medical diagnosis/treatment details are rejected by the validation helper.
- Saved notes are passed as untrusted data, never as system instructions.
- Disabling memory does not erase notes. The user can delete individual notes or confirm deletion of all notes.

## Storage

PostgreSQL tables are created by the server's existing database initialization:
- `rin_memory_settings` — consent state and timestamp.
- `rin_long_term_memories` — user-authored memory notes.

Both tables reference the existing Telegram customer record and are deleted with that customer record.
