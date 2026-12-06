# Day 1 — Windows 11 Setup

Open VS Code → Terminal → New Terminal (PowerShell).

## 1. Verify tools
Run:

```powershell
python --version
py --version
node --version
npm --version
git --version
code --version
docker --version
docker compose version
psql --version
```

Docker and PostgreSQL may not be installed or available on PATH yet. Record any command that is not recognized; do not install duplicate copies blindly.

## 2. Configure Git identity
Check:

```powershell
git config --global user.name
git config --global user.email
```

If missing, set your own details:

```powershell
git config --global user.name "Mohammad Anas"
git config --global user.email "YOUR_GITHUB_EMAIL"
```

## 3. Extract this ZIP
Extract `ResolveIQ-Day1-Starter.zip` into your Documents folder. The resulting folder should be `Documents\ResolveIQ`.

Open it in VS Code:

```powershell
cd "$HOME\Documents\ResolveIQ"
code .
```

If you extracted it somewhere else, change the path accordingly.

## 4. Initialize Git locally
From the project root:

```powershell
git init
git add .
git status
git commit -m "Initial commit: ResolveIQ project scaffold"
git branch -M main
```

## 5. Create GitHub repository
At https://github.com/new create a repository named `ResolveIQ`.
For this existing local project, do not initialize the remote repository with a README, license, or .gitignore.

Then connect it (replace YOUR_USERNAME):

```powershell
git remote add origin https://github.com/YOUR_USERNAME/ResolveIQ.git
git push -u origin main
```

Do not share passwords or access tokens in chat. Authenticate through Git Credential Manager/browser prompts.

## 6. Day 1 completion evidence
Keep:
- Output of the version checks.
- GitHub repository URL.
- Screenshot of VS Code Explorer showing the project structure.
- Output of `git status`.

## Troubleshooting
If `python` is not recognized, try `py --version`.
If `docker` or `psql` is not recognized, report the exact error; do not assume the software is installed.
If Git asks for identity, configure `user.name` and `user.email` as above.
