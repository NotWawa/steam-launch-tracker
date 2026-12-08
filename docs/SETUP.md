# Setup

## 1. Open in VS Code
```bash
code "$HOME/Downloads/ML, AI & Coding Projects/Development Workspace/STEAM Project"
```
(Or VS Code → File → Open Folder… → select `STEAM Project`. If `code` isn't found: Command Palette → "Shell Command: Install 'code' command in PATH".)
Accept the "recommended extensions" prompt. Project settings live in `.vscode/` and are shared via Git; your personal settings stay in VS Code's user settings.

## 2. Python environment (if the project is Python)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pytest
pytest
```
Record dependencies in `requirements.txt` (`pip freeze > requirements.txt`) so `.venv/` never needs to be committed or backed up.

## 3. Secrets
`cp .env.example .env`, fill in values. `.env` is git-ignored.

## 4. Postman
1. Postman → **Import** → drag in `postman/STEAM Project.postman_collection.json` and `postman/STEAM Project - Local.postman_environment.json`.
2. Select the **STEAM Project - Local** environment (top-right) and put your key in `apiKey` → **Current value**.
3. After editing requests, re-export the collection (v2.1) over the file in `postman/`.
Optional: the Postman VS Code extension lets you run the same requests inside VS Code.

## 5. Git / GitHub
```bash
git init -b main
git add .
git commit -m "Initial project scaffold"
gh repo create steam-project --private --source=. --push
```
Commit: `src/`, `tests/`, `docs/`, `postman/` (no secrets), `.vscode/` shared files, `README.md`, `.gitignore`, `.env.example`, `requirements.txt`, small `data/sample/` files.
Never commit: `.env`, keys/tokens, `.venv/`, `node_modules/`, large/raw datasets, model weights, generated outputs.
Check before each push: `git status` (nothing unexpected), `git log origin/main..` (unpushed commits).
GitHub holds only what is committed **and pushed**; local datasets and `.env` need a separate backup.
