# Setting Up Branch Protection - Web UI Guide

## 🎯 Goal
Ensure only Gradient-Ascent-IN organization owners (admins) can merge to the main branch.

---

## ✅ Step-by-Step Setup (Easiest Method)

### Step 1: Open Repository Settings
1. Go to: https://github.com/Gradient-Ascent-IN/loan-eligibility-engine
2. Click **Settings** tab
3. Click **Branches** in left sidebar

### Step 2: Add Branch Protection Rule
1. Click **Add rule** button
2. Branch pattern name: `main`

### Step 3: Configure Protection Settings

Check the following boxes:

#### ✅ Essential Settings
- [x] **Require a pull request before merging**
  - [x] Require approval from reviewers
    - Number of required reviews: `1`
  - [x] Require review from code owners
  - [x] Dismiss stale pull request approvals when new commits are pushed
  - [x] Require approval of the most recent reviewable push
  
- [x] **Require status checks to pass before merging**
  - [x] Require branches to be up to date before merging
  - [x] Require conversation resolution before merging

#### 🔒 Admin Enforcement
- [x] **Restrict who can push to matching branches**
  - Select: `Restrict to administrators`

- [x] **Require a pull request before merging** (already checked above)

- [x] **Enforce all the above rules for administrators**

### Step 4: Create the Rule
Click **Create** button at the bottom

---

## ✅ Verification

After setup, verify:

1. Go to https://github.com/Gradient-Ascent-IN/loan-eligibility-engine/settings/branches
2. You should see the rule for `main` branch
3. All settings should be checked as shown above

---

## 🎯 Result

Only these users can merge to `main`:
- raghavendra-np (admin)
- pradeep-gda (admin)

Others must:
- Create pull request
- Get 1 approval from a code owner
- Pass all status checks
- Have up-to-date branch

---

## Alternative: Using GitHub CLI (If Web UI doesn't work)

If you prefer command line, try this simpler command:

```bash
gh repo view Gradient-Ascent-IN/loan-eligibility-engine --json name
```

Then manually update via web UI (more reliable).

---

## 📸 Screenshots Reference

The settings should look like:
```
Branch protection rule for: main

✅ Require a pull request before merging
   ✅ Require approval from reviewers (1)
   ✅ Require review from code owners
   ✅ Dismiss stale pull request approvals
   
✅ Require status checks to pass before merging
   ✅ Require branches to be up to date
   
✅ Restrict who can push to matching branches
   Selection: Administrators
   
✅ Include administrators
```

---

## 🚀 Done!

Your repository is now secure. Only admins can merge to main.

