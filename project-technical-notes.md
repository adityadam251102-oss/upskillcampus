# Project Technical Notes

## Project framing

The repository contains four independent applications, corresponding to the four options in the supplied Python Project brief. They are grouped in one repository and described together in the internship report, but they do not share a single runtime or database.

## Feature map

| Application | Main modules | Data persistence | User interface | Core validation |
|---|---|---|---|---|
| URL Shortener | `url_shortener.py` | SQLite | Local browser-based HTTP interface | HTTP/HTTPS URL validation, generated short-code lookup |
| File Organizer | `file_organizer.py` | File system | Command line | Existing directory, extension-based classification, preview mode, collision-safe destination |
| Password Manager | `password_manager.py` | Encrypted JSON vault | Command line with secure password prompts | Required fields, duplicate check, Scrypt key derivation, Fernet token authentication |
| Quiz Game | `quiz_game.py` | JSON question file | Command line | JSON structure, non-empty options, valid answer key, input-choice validation |

## Design and safety controls

### URL Shortener
- Only HTTP and HTTPS schemes are accepted; malformed URLs and embedded credentials are rejected.
- SQLite queries use parameters.
- Short codes are generated using Python's `secrets` module and stored under a primary-key constraint.
- The web server binds to localhost by default. Production deployment has not been performed.

### File Organizer
- Move planning is separated from execution.
- Dry-run preview is the default; `--apply` is required to move files.
- Symbolic links are skipped; destination collisions are resolved with a numbered suffix rather than overwriting.
- Users are instructed to back up important files before applying changes.

### Password Manager
- Scrypt derives a symmetric key from the master password and stored random salt.
- Fernet provides authenticated encryption of the vault payload.
- Password inputs use `getpass`; list output omits passwords; vault writes use a temporary file and atomic replacement.
- The design has no master-password reset or recovery and has not undergone independent security review.

### Quiz Game
- The question bank is separate from application logic.
- Question text, options and answer labels are validated before the quiz starts.
- User input is checked against the permitted option labels; scoring is case-insensitive.

## Test coverage and recorded run

The root-level suite contains 17 tests. On 31 December 2026 it passed with Python 3.13.9 using `python -m unittest discover -s . -p 'test_*.py' -v`. Python 3.10, 3.11, and 3.12 were unavailable locally; the workflow is configured for those versions, but no CI result is claimed in this record. See `TEST_RESULTS_2026-12-31.txt` for details.

- URL Shortener: HTTP/HTTPS validation, rejection of invalid/credential-bearing URLs, SQLite persistence and code resolution.
- File Organizer: dry-run behavior, file movement when explicitly applied, and destination collision handling.
- Password Manager: encryption/decryption, wrong-master-password rejection, vault CRUD and password-generation rules.
- Quiz Game: question-bank load, invalid answer-key rejection and score calculation.
- NumPy/Pandas practical: median imputation, numerical metrics, sensor grouping, alert selection and output-file creation.

These are functional tests, not load, penetration, usability, or production acceptance tests. The URL Shortener closes SQLite connections explicitly so database files can be removed or replaced after use, including on Windows.

## Unverified interfaces and operational constraints

No USC_TIA platform access, approved API specification, account credentials, deployment environment or named integration task were supplied. The project therefore makes no claim of integration with UCT systems or use of actual UCT operational data.
