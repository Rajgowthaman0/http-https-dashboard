# 🎬 Visual Step-By-Step Guide

## PART 1️⃣: Create Project on GitHub Website

### Step 1: Go to GitHub
- Open browser
- Go to: **https://github.com/new**

### Step 2: Fill the Form
You see this form:

```
┌─────────────────────────────────────┐
│ Repository name *                   │
│ [http-https-dashboard]              │  ← Type this
│                                     │
│ Description                         │
│ [Live HTTP vs HTTPS traffic ...]    │  ← Type this
│                                     │
│ ◯ Public  ◉ Private                │  ← Click Public
│                                     │
│ ☐ Add a README file                │  ← Leave UNCHECKED
│                                     │
│         [Create repository]         │  ← Click this
└─────────────────────────────────────┘
```

### Step 3: Click Create
You'll see a new page with a URL:
```
https://github.com/YOUR_USERNAME/http-https-dashboard
```

**Done! The empty project exists on GitHub now.**

---

## PART 2️⃣: Upload Your Files from Computer

### Step 1: Open PowerShell

Right-click desktop → PowerShell → Run PowerShell

OR open Start menu → type "PowerShell" → click it

### Step 2: Navigate to Your Project

**Type exactly this:**
```
cd "C:\Users\RajGowtham\Documents\project"
```

Press Enter.

**You should see:**
```
C:\Users\RajGowtham\Documents\project>
```

✅ If you see this, you're in the right place!

### Step 3: Initialize Git

**Type:**
```
git init
```

Press Enter.

**You'll see:**
```
Initialized empty Git repository in C:\Users\RajGowtham\Documents\project\.git
```

✅ Done!

### Step 4: Add All Files

**Type:**
```
git add .
```

Press Enter. (No visible output is normal)

✅ All your files are now marked for upload!

### Step 5: Save with a Message

**Type:**
```
git commit -m "Initial commit: HTTP vs HTTPS dashboard"
```

Press Enter.

**You'll see something like:**
```
[main (root-commit) abc1234] Initial commit: HTTP vs HTTPS dashboard
 7 files changed, 500 insertions(+)
 create mode 100644 README.md
 create mode 100644 server.py
 ...
```

✅ Your files are saved as a "checkpoint"!

### Step 6: Connect to GitHub

⚠️ **IMPORTANT: Replace `YOUR_USERNAME` with your GitHub username**

**Example:** If your GitHub username is `john123`, type:
```
git remote add origin https://github.com/john123/http-https-dashboard.git
```

**Type this command (with YOUR username):**
```
git remote add origin https://github.com/YOUR_USERNAME/http-https-dashboard.git
```

Press Enter. (No output is normal)

✅ Your computer now knows where to upload!

### Step 7: Upload Everything

**Type:**
```
git branch -M main
```

Press Enter. (No output is normal)

**Then type:**
```
git push -u origin main
```

Press Enter.

### Step 8: Enter Your GitHub Password

You'll see:
```
Username for 'https://github.com': 
```

**Type your GitHub username**, press Enter.

```
Password for 'https://github.com':
```

**Type your GitHub password** (it won't show as you type), press Enter.

⚠️ **If you have 2-Factor Authentication:**
- Don't use your password
- Instead: Create a token at https://github.com/settings/tokens
- Copy that token and paste it as the password

### Step 9: Success!

You'll see:
```
Enumerating objects: 7, done.
Counting objects: 100% (7/7), done.
...
To https://github.com/YOUR_USERNAME/http-https-dashboard.git
 * [new branch]      main -> main
Branch 'main' set up to track remote branch 'main' from 'origin'.
```

✅ **YOUR PROJECT IS NOW ON GITHUB! 🎉**

---

## PART 3️⃣: Verify Success

### Check on GitHub

1. Open browser
2. Go to: `https://github.com/YOUR_USERNAME/http-https-dashboard`
3. You should see:
   - All your files listed (server.py, app.js, index.html, etc.)
   - Your README.md displayed as blue text
   - A green "Code" button
   - Star and Fork buttons

**If you see all this → SUCCESS!**

---

## Copy-Paste Version (For Fast Users)

Open PowerShell, navigate to project folder, then paste these commands **one by one**:

```powershell
cd "C:\Users\RajGowtham\Documents\project"
git init
git add .
git commit -m "Initial commit: HTTP vs HTTPS dashboard"
git remote add origin https://github.com/YOUR_USERNAME/http-https-dashboard.git
git branch -M main
git push -u origin main
```

When you get to the last command, enter your GitHub username and password.

---

## 🚨 Common Issues & Fixes

### Issue 1: "cd: The term 'cd' is not recognized"

**Solution:** Open PowerShell, not Command Prompt!

- ❌ Command Prompt (wrong)
- ✅ PowerShell (correct)

Start menu → Search "PowerShell" → Click it

### Issue 2: "Repository not found"

**Causes:**
1. You didn't create the project on https://github.com/new first
2. The name doesn't match (GitHub says `http-https-dashboard` but you typed `http-https-dashboard` differently)
3. You have a typo in YOUR_USERNAME

**Fix:**
- Double-check your GitHub username at https://github.com/settings/profile
- Make sure you created the project at https://github.com/new
- Check the exact spelling

### Issue 3: "Permission denied (publickey)"

**Solution:** Use HTTPS instead of SSH

Already using HTTPS? Then:
1. Go to https://github.com/settings/tokens
2. Click "Generate new token"
3. Give it any name
4. Check: ☑ repo
5. Click "Generate token"
6. Copy the token (it's a long string)
7. When Git asks for password, paste this token

### Issue 4: Nothing Happens / Seems Stuck

**Solution:** You might be waiting for password input!

Look at PowerShell carefully. Do you see:
```
Username for 'https://github.com':
```

If yes, type your username and press Enter.

---

## Next Steps (After Success)

### Make Changes Later

```powershell
cd "C:\Users\RajGowtham\Documents\project"
git add .
git commit -m "Added new feature"
git push
```

### Add More Details to GitHub

1. Go to your project: https://github.com/YOUR_USERNAME/http-https-dashboard
2. Click ⚙️ Settings
3. Scroll down to "About"
4. Add topics: `network-security` `scapy` `education` etc.
5. This helps people discover your project!

---

## Quick Reference Card

Print this out! 📋

```
FIRST TIME SETUP:
1. git init
2. git add .
3. git commit -m "message"
4. git remote add origin https://github.com/USERNAME/repo.git
5. git branch -M main
6. git push -u origin main

EVERY TIME AFTER:
1. git add .
2. git commit -m "message"
3. git push
```

---

## Questions?

**Ask me:**
- What does "push" mean?
- What is "main" branch?
- Why can't I see my files after `git add .`?
- How do I delete my project from GitHub?
- Can I make my project private?

I'll explain! 😊
