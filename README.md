# upskillcampus - Python Application Suite

**Prepared by:** Aditya Dam  
**Programme:** Free Winter Internship in Python - 2026  
**Project scope:** Four independent Python applications, with a supporting NumPy/Pandas practical.

This repository consolidates all four Python project options supplied in the project brief. The applications are separate programs rather than one coupled production system.

## Included applications

| Application | Main purpose | Implementation |
|---|---|---|
| URL Shortener | Turn long HTTP(S) links into short local links and redirect to the saved destination | Python standard library HTTP server, SQLite, random short codes, input validation |
| File Organizer | Sort files into folders based on file extension | `pathlib`, directory traversal, dry-run preview, collision-safe destinations |
| Password Manager | Store and retrieve account passwords in an encrypted local vault | Scrypt key derivation, Fernet authenticated encryption, `getpass`, secure random password generation |
| Quiz Game | Run a multiple-choice quiz from an editable question bank | JSON question bank, schema validation, input checking, scoring |

## Supporting learning practical

`learning_practicals/week03_numpy_pandas/` contains the Week 3 IoT Sensor Data Analyzer used to practise NumPy arrays/operations and Pandas data preparation, filtering, grouping and exports. The input readings are **synthetic training data**, not UCT telemetry or customer data. The exercise is supplementary learning evidence; it is not represented as one of the four main applications.

## Requirements

- Python 3.10 or later
- Packages in `requirements.txt` (`cryptography`, `numpy`, `pandas`)
- Internet access is not required to run the applications after dependencies are installed.

### Windows PowerShell setup

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### macOS / Linux setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the applications

Run each application from the repository root in its own terminal session as appropriate.

### 1. URL Shortener

```bash
python url_shortener.py
```

Open `http://127.0.0.1:5000` in a browser. Submit an HTTP or HTTPS URL. The short-code mapping is stored in a local SQLite file (`url_shortener.db`). Stop the server with `Ctrl+C`.

Optional parameters:

```bash
python url_shortener.py --host 127.0.0.1 --port 5001 --db ./data/links.db
```

`PUBLIC_BASE_URL` can be set when testing behind a trusted reverse proxy. The included server is a local demonstration. Public deployment requires HTTPS, authentication or abuse controls as appropriate, rate limiting, logging/monitoring, and an operational security review.

### 2. File Organizer

Preview the move plan first (default; no files are moved):

```bash
python file_organizer.py "C:\Users\YourName\Downloads"
```

Apply the moves only after reviewing the preview and backing up important files:

```bash
python file_organizer.py "C:\Users\YourName\Downloads" --apply
```

To include nested directories:

```bash
python file_organizer.py "C:\Users\YourName\Downloads" --recursive
```

The organizer classifies by extension, skips symbolic links, avoids overwriting existing files, and does not re-process its own category folders. It is not a duplicate-content detector.

### 3. Password Manager

Create a new encrypted vault:

```bash
python password_manager.py init
```

Add an entry (the password is prompted securely):

```bash
python password_manager.py add Email alice@example.com
```

Generate and store a password:

```bash
python password_manager.py add Email alice@example.com --generate
```

List service and username labels without displaying passwords:

```bash
python password_manager.py list
```

Retrieve or delete an entry:

```bash
python password_manager.py get Email alice@example.com
python password_manager.py delete Email alice@example.com
```

Generate a password without saving it:

```bash
python password_manager.py generate --length 24
```

The default encrypted vault is `~/.uct_python_projects/vault.json`. A different path can be supplied before the subcommand using `--vault`. The master password is not stored. If it is lost, the vault cannot be recovered. Keep a protected backup and never commit a personal vault or real credentials to GitHub. This is an educational implementation, not a replacement for an independently audited password manager.

### 4. Quiz Game

```bash
python quiz_game.py
```

Questions are loaded from `questions.json`. To use another JSON file or shuffle the questions:

```bash
python quiz_game.py --questions questions.json --shuffle
```

Each question object contains `question`, `options` (label-to-text mapping) and `answer` (one option label). `explanation` is optional.

## Run all automated tests

From the repository root:

```bash
python -m unittest discover -s tests -v
```

The consolidated suite covers the four applications and the supporting Week 3 practical. The current development run produced **17 passing tests** (12 tests for the four applications and 5 tests for the NumPy/Pandas practical). GitHub Actions is configured to run the same suite on Python 3.10, 3.11 and 3.12 after the repository is published.

## Repository structure

```text
upskillcampus/
├── .github/workflows/python-tests.yml
├── docs/
│   ├── architecture/
│   └── project-technical-notes.md
├── PythonApplicationSuite_Aditya_Dam_USC_UCT.pdf
├── learning_practicals/
│   └── week03_numpy_pandas/
│       ├── data/iot_sensor_readings.csv
│       ├── output/                  # sample generated outputs
│       ├── sensor_analysis.py
│       ├── README.md
│       └── WEEK3_EXERCISES.md
├── tests/
├── file_organizer.py
├── password_manager.py
├── quiz_game.py
├── questions.json
├── requirements.txt
├── url_shortener.py
└── README.md
```

For the required GitHub upload order and link checks, see `docs/GITHUB_PUBLICATION_CHECKLIST.md`.

## Quality, scope and limitations

- The current automated suite is functional/unit-level coverage. It does not establish production readiness, load capacity, penetration-test status or UCT platform compatibility.
- URL shortener: locally bound by default; a public service requires additional abuse prevention, authentication policy, HTTPS, rate controls and monitoring.
- File organizer: preview-first; review the generated move plan and keep backups before using `--apply`.
- Password manager: local encrypted storage using Scrypt-derived Fernet keys; master-password recovery is not provided.
- Quiz game: the supplied question bank is sample content and can be extended with validated JSON records.
- Week 3 practical: generated output is based on a small synthetic sample. Its alert thresholds are illustrative only.
- No USC_TIA credentials, documented APIs, test environment or integration requirement were included in the supplied materials. No integration with UCT Insight, FactoryWatch or another UCT platform is claimed.

## Learning and evidence boundaries

The weekly evidence documents Python fundamentals and conditional statements (Weeks 1-2), NumPy/Pandas learning and the supporting sensor-data practical (Week 3), and additional Python knowledge checks (Week 4 and Quiz 3). The four-application suite is the consolidated coding deliverable prepared against the four options listed in the supplied project brief. Review and understand the code before demonstrating it. No mentor approval, company deployment, production-data validation or GitHub publication is claimed until those activities are actually completed.
