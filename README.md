# Fake Website Lookalike Detector

A small Flask web app that screens a submitted domain against a local brand list. It uses **Levenshtein edit distance**, a basic **Unicode homoglyph mapping**, and simple brand/subdomain checks to flag potential typosquatting.

> This is an educational defensive screening tool. A warning is not proof of malicious intent, and no warning does not prove a domain is safe. It does not visit, resolve, or scan submitted websites.

## Features

- Accepts a domain name or URL.
- Converts internationalized domains to IDNA form for comparison.
- Compares the main domain label against `brands.json`.
- Reports edit distance and string similarity.
- Flags a small set of common Greek/Cyrillic homoglyph substitutions.
- Runs locally; no submitted domain is sent to an external service.

## Requirements

- Python 3.10+
- Visual Studio Code
- Python extension for VS Code (recommended)

## Run in VS Code (Windows PowerShell)

1. Extract the ZIP and open the extracted `fake-website-lookalike-detector` folder in VS Code.
2. Open **Terminal → New Terminal**.
3. Create a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run this once in that terminal, then activate again:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. Start the app:

   ```powershell
   python app.py
   ```

6. Open **http://127.0.0.1:5000** in your browser. Stop the server with `Ctrl+C`.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Customize the brand list

Edit `brands.json`. Use lowercase brand names without spaces, one string per entry. The detector compares the second-level domain label (for example, `paypal` in `paypal.com`) with those entries.

The homoglyph table is intentionally limited and transparent; it is not a complete Unicode confusables database.

## Push to GitHub

Create an empty repository on GitHub (do not initialize it with a README if you already have this project README). Then run these commands in the VS Code terminal from the project folder:

```bash
git init
git add .
git commit -m "Initial commit: lookalike domain detector"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Replace the URL with your own repository URL. GitHub may ask you to sign in through your browser or authenticate using Git Credential Manager. Never put a password or access token directly in source code.

## Project structure

```text
fake-website-lookalike-detector/
├── app.py
├── detector.py
├── brands.json
├── requirements.txt
├── templates/
│   └── index.html
├── static/
│   └── style.css
└── tests/
    └── test_detector.py
```

## Important limitations

- The brand list is small and manually maintained.
- Similarity is heuristic and can produce false positives or miss sophisticated attacks.
- The tool does not check domain registration, DNS, TLS certificates, website content, or reputation.
- For real-world use, add a maintained brand inventory and a comprehensive Unicode confusables dataset, and combine this signal with other security checks.


## Enhanced version features

- Rule-based heuristic risk indicator (0–100), not a probability.
- Local SQLite scan history, created automatically as `history.db`.
- Dashboard counters for total scans, potential matches, and no-close-match results.
- CSV export and clear-history controls.
- Responsive red-and-black dashboard.

The app still does not visit, resolve, crawl, or assess live websites. A no-match result does not prove a domain is safe.
