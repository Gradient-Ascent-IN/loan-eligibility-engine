# Contributing to Loan Eligibility Engine

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to the project.

## 🎯 Code of Conduct

- Be respectful and professional
- Help others learn and grow
- Report issues constructively
- Focus on the code, not the person

## 🚀 Getting Started

### Prerequisites
- Python 3.11+ (Python 3.14 has Chainlit compatibility issues)
- Git
- pip (Python package manager)

### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/your-org/loan-eligibility-engine.git
cd loan-eligibility-engine

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Add your OpenAI API key
nano .env
```

## 📝 Commit Guidelines

### Commit Message Format

```
<type>: <subject>

<body>

<footer>
```

### Types
- **fix**: Bug fixes
- **feat**: New features
- **refactor**: Code refactoring
- **perf**: Performance improvements
- **docs**: Documentation changes
- **test**: Test additions/updates
- **style**: Code style changes (formatting, etc.)
- **chore**: Build, dependencies, etc.

### Examples

```bash
git commit -m "fix: escape user input in LLM prompts to prevent injection"
git commit -m "feat: add property caching for performance improvement"
git commit -m "docs: update README with REST API blueprint"
```

## 🧪 Testing

### Run Syntax Validation
```bash
python3 -m py_compile constants.py config.py engine.py llm.py app.py
```

### Test Core Logic
```python
from engine import compute_eligibility

result = compute_eligibility({
    "monthly_income": 50000,
    "existing_emi": 0,
    "down_payment": 500000,
    "loan_tenure_years": 15
})

assert result["status"] == "Eligible"
assert result["property_budget"] > 0
```

## 📋 Pull Request Process

1. **Create a branch**
   ```bash
   git checkout -b fix/issue-description
   # or
   git checkout -b feat/feature-name
   ```

2. **Make changes**
   - Follow the coding style
   - Add type hints
   - Update docstrings
   - Write clear commit messages

3. **Test your changes**
   - Run syntax validation
   - Test affected functionality
   - Check for regressions

4. **Push and create PR**
   ```bash
   git push origin fix/issue-description
   ```
   - Write clear PR title and description
   - Link related issues
   - Provide testing evidence

5. **Address review comments**
   - Respond to feedback
   - Make requested changes
   - Push updates to the same branch

## 💻 Coding Standards

### Python Style
- Follow PEP 8
- Use type hints for all functions
- Use meaningful variable names
- Keep functions focused and small

### Example
```python
def validate_field(
    field_name: str,
    raw_value: Any,
    known_monthly_income: Optional[float] = None
) -> Dict[str, Any]:
    """Validate a single field with Python-first heuristics, LLM fallback."""
    # Implementation
    return validation_result
```

### Documentation
- Add docstrings to all functions
- Update README for user-facing changes
- Add comments for complex logic
- Keep documentation up-to-date

## 🔒 Security Guidelines

### Before Committing
- ✅ Never commit `.env` files (only `.env.example`)
- ✅ Never commit API keys or credentials
- ✅ Ensure user input is properly escaped
- ✅ Review security implications of changes
- ✅ Don't hardcode sensitive values

### Reporting Security Issues
- Do NOT open public issues for security vulnerabilities
- Email security concerns to: pradeep@gradientascent.in
- Include: description, impact, and reproduction steps

## 📚 Project Structure

```
loan-eligibility-engine/
├── Core Logic
│   ├── engine.py          # Calculations
│   ├── llm.py            # LLM orchestration
│   └── app.py            # UI layer
│
├── Configuration
│   ├── constants.py       # Static values
│   ├── config.py         # Environment config
│   └── .env.example      # Config template
│
├── Prompts
│   ├── conversation_prompt.py
│   ├── extract_prompt.py
│   ├── validate_prompt.py
│   └── answer_prompt.py
│
└── Documentation
    ├── README.md
    ├── CONTRIBUTING.md
    └── PROJECT_SUMMARY.md
```

## 🎯 Areas for Contribution

### High Priority
- [ ] Implement FastAPI REST API wrapper
- [ ] Add comprehensive unit tests
- [ ] Create Docker configuration
- [ ] Add database persistence layer

### Medium Priority
- [ ] Improve error messages
- [ ] Add more property data
- [ ] Enhance logging
- [ ] Create admin dashboard

### Low Priority
- [ ] Code optimizations
- [ ] Additional property filters
- [ ] UI/UX improvements
- [ ] Documentation enhancements

## 📖 Documentation

### When to Update Docs
- ✅ When adding features
- ✅ When changing configuration
- ✅ When fixing bugs that affected usage
- ✅ When improving clarity

### What to Document
- Setup instructions
- Configuration options
- API endpoints
- Error messages
- Example usage

## 🐛 Reporting Bugs

### Bug Report Template
```markdown
**Title**: [Brief description]

**Environment**:
- Python version: 3.11/3.12
- OS: [Your OS]
- Branch: [main/development]

**Description**:
[Clear description of the bug]

**Steps to Reproduce**:
1. ...
2. ...
3. ...

**Expected Behavior**:
[What should happen]

**Actual Behavior**:
[What actually happened]

**Logs/Screenshots**:
[Any relevant output]
```

## 💡 Suggesting Features

### Feature Request Template
```markdown
**Title**: [Brief description]

**Problem**:
[Describe the problem or use case]

**Solution**:
[Describe your proposed solution]

**Alternatives**:
[Any alternative approaches]

**Additional Context**:
[Any other relevant information]
```

## 🔄 Release Process

Maintainers will:
1. Review and merge contributions
2. Update version numbers
3. Update CHANGELOG
4. Create release tags
5. Deploy to production

## 📞 Questions?

- Check existing issues and PRs
- Review documentation
- Email: pradeep@gradientascent.in

## 📜 License

By contributing, you agree that your contributions will be licensed under the same license as the project.

---

**Thank you for contributing!** 🙏
