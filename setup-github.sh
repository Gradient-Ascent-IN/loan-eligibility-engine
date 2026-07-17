#!/bin/bash
# GitHub Setup Script for Mac with Google SSO
# This script automates the GitHub CLI setup process

set -e

echo "=================================="
echo "🚀 GitHub Setup for Mac (Google SSO)"
echo "=================================="
echo ""

# Step 1: Check/Install Homebrew
if ! command -v brew &> /dev/null; then
    echo "📦 Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi

# Step 2: Check/Install GitHub CLI
if ! command -v gh &> /dev/null; then
    echo "📥 Installing GitHub CLI..."
    brew install gh
else
    echo "✅ GitHub CLI already installed"
fi

# Step 3: Check if authenticated
echo ""
echo "🔐 Checking GitHub authentication..."
if gh auth status &> /dev/null; then
    echo "✅ Already authenticated with GitHub"
    gh auth status
else
    echo "⏳ Opening browser for GitHub authentication..."
    gh auth login
fi

# Step 4: Configure Git credential helper
echo ""
echo "🔧 Configuring Git credential helper..."
git config --global credential.helper gh
echo "✅ Git will now use GitHub CLI for authentication"

# Step 5: Set Git user details
echo ""
echo "👤 Configuring Git user details..."
git config --global user.name "Pradeep Sharma"
git config --global user.email "pradeep@gradientascent.in"
echo "✅ Git user configured:"
echo "   Name:  $(git config --global user.name)"
echo "   Email: $(git config --global user.email)"

# Step 6: Verification
echo ""
echo "✅ VERIFICATION"
echo "=================================="
echo "GitHub CLI Status:"
gh auth status
echo ""
echo "Git Configuration:"
echo "  Credential Helper: $(git config --global credential.helper)"
echo "  User Name:        $(git config --global user.name)"
echo "  User Email:       $(git config --global user.email)"

echo ""
echo "✅ SETUP COMPLETE!"
echo "=================================="
echo ""
echo "🎯 Next Steps:"
echo "  1. cd to your project directory"
echo "  2. Run: git init"
echo "  3. Run: git add ."
echo "  4. Run: git commit -m 'Initial commit'"
echo "  5. Run: git remote add origin https://github.com/your-org/your-repo"
echo "  6. Run: git push -u origin main"
echo ""
echo "No password prompts needed - Google SSO works seamlessly!"
echo ""
