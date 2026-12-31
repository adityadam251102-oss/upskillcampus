# Upskillcampus Python Internship Projects

This repository contains four independent Python applications and a Week 3 NumPy/Pandas practical. The applications are educational projects; the IoT readings are synthetic sample data, not UCT data or readings from deployed devices.

## Requirements and setup

Python 3.10 or later is intended. NumPy, Pandas, and `cryptography` are the only third-party runtime dependencies. The other applications use the Python standard library.

```bash
python -m venv .venv
```

Activate the environment (`.venv\\Scripts\\activate` in PowerShell, or `source .venv/bin/activate` on macOS/Linux), then install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Applications

### URL Shortener

Run `python url_shortener.py` and open `http://127.0.0.1:5000`. SQLite data is stored in `url_shortener.db` beside the script by default. Use `--host`, `--port`, and `--db` to choose local settings. It accepts HTTP and HTTPS URLs and uses parameterized SQLite statements. The default is localhost; this demo has no authentication, rate limiting, abuse controls, TLS setup, or production operations.

### File Organizer

Preview a directory without changing it:

```bash
python file_organizer.py path/to/folder
```

Apply the displayed moves with `--apply`; add `--recursive` to include nested files. Existing destinations are assigned numbered names rather than intentionally overwritten. Review the preview and back up important files before applying moves.

### Password Manager

Create and use an encrypted local vault (the default path is `~/.uct_python_projects/vault.json`):

```bash
python password_manager.py init
python password_manager.py add email alice --generate
python password_manager.py list
python password_manager.py get email alice
python password_manager.py delete email alice
python password_manager.py generate --length 24
```

Use `--vault path/to/vault.json` before the subcommand to choose another vault. Master passwords and manually entered secrets are requested with hidden terminal prompts. Scrypt derives the Fernet key; vault data is authenticated and encrypted, and writes use a temporary file and atomic replacement. On POSIX systems the temporary vault file is restricted to owner read/write permissions. Keep a secure backup: there is no password reset or recovery, and loss of the master password makes the vault unavailable. Retrieved and generated passwords are printed to the terminal. This project has not had an independent security review.

### Quiz Game

Run `python quiz_game.py`; use `--shuffle` to randomize question order or `--questions path/to/questions.json` to supply another question bank. The included `questions.json` is resolved relative to the script.

## Week 3 NumPy/Pandas practical

Run `python sensor_analysis.py`. By default it reads the root-level `iot_sensor_readings.csv` and writes `cleaned_readings.csv`, `sensor_summary.csv`, `alerts.csv`, and `overall_metrics.json` into the `output/` directory. Use `--input` and `--output-dir` to choose other paths. The input must include `timestamp`, `sensor_id`, `temperature_c`, `humidity_pct`, and `battery_pct`. Invalid timestamps and empty sensor IDs are discarded; missing or invalid numeric values are filled from the remaining column median.

`WEEK3_EXERCISES.md` contains practice prompts. `project-technical-notes.md` summarizes the design and known constraints.

## Tests

All test files are at the repository root. Run the complete suite with:

```bash
python -m unittest discover -s . -p 'test_*.py' -v
```

The GitHub Actions workflow runs this command on Python 3.10, 3.11, and 3.12. Local version availability and actual results are recorded in `TEST_RESULTS_2026-12-31.txt` after running the suite.

## Scope and limitations

These are local learning applications. No UCT/USC_TIA integration, deployment, mentor approval, production acceptance, or real-world validation is claimed. The tests cover selected functional behavior and are not security, load, usability, or production certification tests.
