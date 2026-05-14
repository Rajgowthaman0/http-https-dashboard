# How to Upload to GitHub

## Step 1: Create a GitHub Repository

1. Go to https://github.com/new
2. Repository name: `http-https-dashboard` (or your preferred name)
3. Description: "Browser-based HTTP vs HTTPS traffic capture and comparison dashboard"
4. Choose **Public** (so others can learn from it)
5. Do NOT initialize with README (you already have one)
6. Click **Create repository**

## Step 2: Initialize Git Locally

Open PowerShell in your project directory:

```powershell
cd "C:\Users\RajGowtham\Documents\project"
git init
git add .
git commit -m "Initial commit: HTTP vs HTTPS traffic dashboard"
```

## Step 3: Connect to GitHub & Push

Replace `yourusername` with your GitHub username:

```powershell
git remote add origin https://github.com/yourusername/http-https-dashboard.git
git branch -M main
git push -u origin main
```

You'll be prompted for authentication. Use:
- **Username**: Your GitHub username
- **Password**: A Personal Access Token (create at https://github.com/settings/tokens)

## Step 4: Verify Upload

Visit: `https://github.com/yourusername/http-https-dashboard`

You should see all your files!

---

## What GitHub Shows (Best Practices)

### 1. README.md (What You Just Updated)
GitHub automatically displays this on your repository homepage. It should include:
- ✓ What the project does
- ✓ Installation instructions
- ✓ Quick start guide
- ✓ Features
- ✓ How it works
- ✓ Troubleshooting

### 2. Project Structure
Make sure your folder layout is clean:
```
project/
├── README.md          ← Explains everything
├── .gitignore         ← Excludes unnecessary files
├── requirements.txt   ← Python dependencies
├── server.py          ← Backend server
├── index.html         ← Frontend
├── app.js             ← Frontend logic
├── styles.css         ← Styling
├── data/
│   └── captures.js    ← Sample data
└── docs/
    └── capture-guide.md ← Optional detailed guide
```

### 3. Good Commit Messages

Instead of: `git commit -m "fixes"`

Use clear, descriptive messages:
```powershell
git commit -m "Add live packet capture with Scapy"
git commit -m "Fix dictionary syntax error in classify_packet"
git commit -m "Add responsive CSS for mobile devices"
git commit -m "Update README with full documentation"
```

---

## Future Updates

After initial push, to make changes:

```powershell
# Make your changes
git add .
git commit -m "Descriptive message about what changed"
git push origin main
```

---

## Optional: Add Topics to Repository

On GitHub, go to repository **Settings** → **About** → Add these topics:
- `network-security`
- `packet-capture`
- `http-https`
- `education`
- `scapy`
- `security-dashboard`

This helps others discover your project!

---

## Getting More Visibility

1. **Star the repo** yourself (shows activity)
2. **Write an informative README** ← You've done this!
3. **Add examples** — Include before/after screenshots
4. **Tag releases** — Mark stable versions with v1.0, v1.1, etc.
5. **Share on social media** — Tweet about your project

---

## Troubleshooting GitHub Upload

| Problem | Fix |
|---------|-----|
| "Permission denied (publickey)" | Generate SSH key or use HTTPS with Personal Access Token |
| "fatal: not a git repository" | Run `git init` first |
| Files not appearing on GitHub | Run `git push` (not just `git commit`) |
| Want to change repository name | GitHub Settings → Rename repository |

