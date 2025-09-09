# Security Guidelines

## 🔐 API Key Security

This tool uses OpenAI's API and requires an API key. Follow these security best practices:

### ✅ Do's
- Store your API key in a `.env` file (already in `.gitignore`)
- Use environment variables in production
- Rotate your API keys regularly
- Use the `.env.example` file as a template
- Never commit API keys to version control

### ❌ Don'ts
- Never hardcode API keys in source code
- Never commit `.env` files to git
- Never share API keys in chat/email
- Never log API keys to console
- Never store keys in test files

## 🛡️ Environment Setup

1. **Copy the example file:**
   ```bash
   cp env.example .env
   ```

2. **Add your API key:**
   ```bash
   # Edit .env file
   OPENAI_API_KEY=your_actual_api_key_here
   ```

3. **Verify .env is ignored:**
   ```bash
   git status
   # Should not show .env file
   ```

## 🔍 Security Checklist

Before committing to git, verify:

- [ ] `.env` file is not tracked by git
- [ ] No API keys in source code
- [ ] No hardcoded credentials
- [ ] `.gitignore` includes all sensitive files
- [ ] Test files don't contain real credentials

## 🚨 If You Accidentally Commit Secrets

1. **Immediately rotate your API key** on OpenAI platform
2. **Remove from git history:**
   ```bash
   git filter-branch --force --index-filter \
   'git rm --cached --ignore-unmatch .env' \
   --prune-empty --tag-name-filter cat -- --all
   ```
3. **Force push** (if already pushed):
   ```bash
   git push origin --force --all
   ```

## 📝 Additional Security Notes

- The tool only sends test step descriptions to OpenAI API
- No sensitive data from websites is sent to OpenAI
- Browser automation runs locally on your machine
- Consider using a dedicated OpenAI API key for testing
