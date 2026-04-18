# GitHub Setup Instructions

This guide walks you through initializing a Git repository and pushing your AI Interview Coach project to GitHub.

## Prerequisites

- Git installed on your system ([Download here](https://git-scm.com))
- GitHub account ([Create one here](https://github.com/signup))
- SSH key configured (optional but recommended) or personal access token

## Step 1: Initialize Local Git Repository

Open PowerShell/Terminal in your project directory and run:

```powershell
cd "c:\Users\kartik\IMP FILE\HACKA THON"
git init
```

**Expected output:** `Initialized empty Git repository in ...`

## Step 2: Configure Git User Information

Set your name and email (required for commits):

```powershell
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

To set these globally (for all repositories):

```powershell
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

## Step 3: Add All Project Files

Stage all files for commit (`.gitignore` automatically excludes virtual environments, cache, exports, etc.):

```powershell
git add .
```

Verify what will be committed:

```powershell
git status
```

**Expected:** Shows staged files (should include `.py` files, README.md, requirements.txt, but NOT `.venv/`, `__pycache__/`, or `*.mp4`)

## Step 4: Create Initial Commit

```powershell
git commit -m "Initial commit: AI Interview Coach with gaze tracking, emotion detection, and performance analytics"
```

## Step 5: Create/Prepare GitHub Repository

1. Go to [GitHub.com](https://github.com)
2. Click **New** button (top left, under + menu)
3. Fill in:
   - **Repository name:** `ai-interview-coach`
   - **Description:** "Production-ready AI interview coaching system with real-time gaze tracking, emotion analysis, and performance metrics"
   - **Visibility:** Public (or Private if preferred)
   - **Initialize with:** Do NOT check any boxes (we already have local files)
4. Click **Create repository**
5. Copy the repository URL (appears after creation)

## Step 6: Connect to Remote Repository

```powershell
git remote add origin https://github.com/YOUR_USERNAME/ai-interview-coach.git
```

Replace `YOUR_USERNAME` with your GitHub username.

To verify the connection:

```powershell
git remote -v
```

**Expected output:**
```
origin  https://github.com/YOUR_USERNAME/ai-interview-coach.git (fetch)
origin  https://github.com/YOUR_USERNAME/ai-interview-coach.git (push)
```

## Step 7: Set Default Branch to Main

```powershell
git branch -M main
```

## Step 8: Push to GitHub

### Option A: HTTPS (Username + Password)

**For newer GitHub accounts (requires Personal Access Token):**

```powershell
git push -u origin main
```

When prompted, enter your GitHub username and use a **Personal Access Token** as password:
1. Go to GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generate new token with `repo` scope
3. Use the token as your password

### Option B: SSH (Recommended - No Password Required)

1. **Generate SSH key** (if you haven't already):
   ```powershell
   ssh-keygen -t ed25519 -C "your.email@example.com"
   ```
   Press Enter for default location and leave passphrase empty for passwordless auth.

2. **Add SSH key to GitHub:**
   - Copy your public key: `cat $env:USERPROFILE\.ssh\id_ed25519.pub`
   - Go to GitHub → Settings → SSH and GPG keys → New SSH key
   - Paste the public key and save

3. **Update remote URL to use SSH:**
   ```powershell
   git remote set-url origin git@github.com:YOUR_USERNAME/ai-interview-coach.git
   ```

4. **Push to GitHub:**
   ```powershell
   git push -u origin main
   ```

## Step 9: Verify Successful Push

After running `git push`, verify on GitHub:
1. Go to `https://github.com/YOUR_USERNAME/ai-interview-coach`
2. You should see all your project files and the README displayed

## Troubleshooting

### Error: "fatal: 'origin' is not a git repository"

**Solution:** Make sure you ran `git init` first and are in the correct directory.

### Error: "fatal: remote origin already exists"

**Solution:** Remove the existing remote and add it again:
```powershell
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/ai-interview-coach.git
```

### Authentication Failed

**HTTPS Issue:**
- GitHub disabled password authentication. Use Personal Access Token instead
- Generate token at: Settings → Developer settings → Personal access tokens

**SSH Issue:**
- Verify SSH key exists: `ls $env:USERPROFILE\.ssh`
- Add key to ssh-agent: `ssh-add $env:USERPROFILE\.ssh\id_ed25519`
- Test connection: `ssh -T git@github.com`

### Error: "Updates were rejected because the remote contains work"

**Solution:** Your local repository is out of sync. Pull first:
```powershell
git pull origin main
```

Then push again:
```powershell
git push -u origin main
```

## Future Commits

After the initial push, future commits are simpler:

```powershell
git add .
git commit -m "Your commit message"
git push
```

## Optional: GitHub Best Practices

### 1. Add GitHub Topics
- Repository page → About (pencil icon)
- Add topics: `python`, `computer-vision`, `gaze-tracking`, `emotion-analysis`, `ai`

### 2. Enable Actions/CI-CD
- Settings → Actions → General → Allow all actions and reusable workflows

### 3. Add Badges to README
After creating the repo, add to README.md:
```markdown
![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
![Status: Active](https://img.shields.io/badge/status-active-success)
```

## Summary

Your project is now on GitHub! Share the repository URL with others:

```
https://github.com/YOUR_USERNAME/ai-interview-coach
```

---

**Need help?** See the [GitHub Docs](https://docs.github.com/en/get-started) or contact support.
