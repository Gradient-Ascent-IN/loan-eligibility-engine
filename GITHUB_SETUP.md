# GitHub Setup Guide - Mac with Google SSO

This guide explains how to set up Git authentication on Mac using GitHub with Google SSO (pradeep@gradientascent.in).

## 🔐 Authentication Method

We'll use **GitHub CLI (`gh`)** which handles Google SSO seamlessly.

---

## 📋 Step-by-Step Setup

### Step 1: Install GitHub CLI

```bash
# Using Homebrew (recommended)
brew install gh

# Verify installation
gh --version
```

**Already installed?** Skip to Step 2.

---

### Step 2: Authenticate with GitHub CLI

```bash
gh auth login
```

**Follow the prompts:**

```
? What account do you want to log into? GitHub.com
? What is your preferred protocol for Git operations? HTTPS
? Authenticate Git with your GitHub credentials? Yes
? How would you like to authenticate GitHub CLI? Login with a web browser
```

**Web browser will open:**
1. Click "Authorize github"
2. Sign in with Google SSO (pradeep@gradientascent.in)
3. Allow GitHub CLI permissions
4. Return to terminal - you're authenticated! ✅

**Verify authentication:**
```bash
gh auth status
```

Output should show:
```
Logged in to github.com as pradeep (keyring)
```

---

### Step 3: Configure Git to Use GitHub CLI

```bash
# Set Git to use GitHub CLI for credentials
git config --global credential.helper gh
```

**Verify configuration:**
```bash
git config --global credential.helper
```

Should output: `gh`

---

### Step 4: Set Git User Details

```bash
git config --global user.name "Pradeep Sharma"
git config --global user.email "pradeep@gradientascent.in"
```

**Verify:**
```bash
git config --global user.name
git config --global user.email
```

---

### Step 5: Test the Setup

From the loan-eligibility-engine directory:

```bash
# Test push (doesn't actually push yet)
git remote add origin https://github.com/your-org/loan-eligibility-engine.git

# Try a push (this tests authentication)
git push -u origin main
```

**If successful:** 
- ✅ No password prompt
- ✅ Authenticates via Google SSO seamlessly
- ✅ Credentials cached securely in macOS Keychain

---

## 🔧 Complete Configuration

### View All Git Config

```bash
git config --global --list | grep -E "user\.|credential"
```

Expected output:
```
user.name=Pradeep Sharma
user.email=pradeep@gradientascent.in
credential.helper=gh
```

---

## 📝 Quick Command Reference

### First Time Setup (One-time)
```bash
# 1. Install GitHub CLI
brew install gh

# 2. Authenticate
gh auth login

# 3. Configure Git
git config --global credential.helper gh
git config --global user.name "Pradeep Sharma"
git config --global user.email "pradeep@gradientascent.in"
```

### Creating Repository & Pushing Code
```bash
# Navigate to project
cd loan-eligibility-engine

# Initialize git (if not already done)
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Loan Eligibility Engine v1.0.0"

# Create repository on GitHub (using gh CLI)
gh repo create loan-eligibility-engine --public --source=. --remote=origin --push

# Or if repo already exists on GitHub:
git remote add origin https://github.com/your-org/loan-eligibility-engine.git
git branch -M main
git push -u origin main
```

---

## 🔒 Security Features

### Keychain Storage
- Credentials stored securely in macOS Keychain
- No passwords stored in plain text
- Auto-unlocks with Mac login

### Token Expiry
- GitHub CLI tokens have expiration dates
- Automatically refreshed when needed
- No manual re-authentication usually required

### Revoke Access Anytime
```bash
gh auth logout
```

---

## ❓ Troubleshooting

### Issue: "gh: command not found"
```bash
# Reinstall GitHub CLI
brew install gh
```

### Issue: Authentication timeout
```bash
# Re-authenticate
gh auth logout
gh auth login
```

### Issue: "Could not authenticate"
1. Check internet connection
2. Try: `gh auth refresh -h github.com`
3. If still fails: `gh auth logout` → `gh auth login`

### Issue: Git push still asks for password
```bash
# Verify credential helper is set
git config --global credential.helper
# Should output: gh

# If not set, configure it
git config --global credential.helper gh

# Clear old credentials from Keychain
git credential-osxkeychain erase
# Press Ctrl+D twice
```

---

## 🎯 Best Practices

### For Each Project
```bash
# (Usually already set globally, but can override per project)
git config user.name "Pradeep Sharma"
git config user.email "pradeep@gradientascent.in"
```

### SSH Alternative (Optional)
If you prefer SSH (doesn't need GitHub CLI each time):

```bash
# Generate SSH key
ssh-keygen -t ed25519 -C "pradeep@gradientascent.in"

# Add to keychain
ssh-add --apple-use-keychain ~/.ssh/id_ed25519

# Add public key to GitHub
cat ~/.ssh/id_ed25519.pub | pbcopy
# Then add to https://github.com/settings/keys

# Use SSH for cloning
git clone git@github.com:your-org/loan-eligibility-engine.git
```

---

## ✅ Verification Checklist

- [ ] GitHub CLI installed (`brew install gh`)
- [ ] Logged in with Google SSO (`gh auth status` shows authenticated)
- [ ] Git credential helper configured (`git config --global credential.helper` = `gh`)
- [ ] User name configured (`git config --global user.name`)
- [ ] User email configured (`git config --global user.email`)
- [ ] Test push successful (no password prompt)

---

## 📚 Additional Resources

- [GitHub CLI Documentation](https://cli.github.com/manual)
- [GitHub SSO Documentation](https://docs.github.com/en/enterprise-cloud@latest/authentication/authenticating-with-saml-sso)
- [Git Configuration](https://git-scm.com/book/en/v2/Git-Internals-Environment-Variables)

---

## 🚀 You're Ready!

Once setup is complete, you can:
```bash
# Push your loan-eligibility-engine project
cd loan-eligibility-engine
git push origin main
```

No passwords needed - GitHub CLI handles authentication seamlessly! 🎉

---

**Setup Date:** July 16, 2026  
**Mac OS:** Tested on Mac with Apple Silicon and Intel  
**GitHub CLI Version:** 2.x+
