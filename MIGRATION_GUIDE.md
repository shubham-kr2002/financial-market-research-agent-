# Migration Guide: OpenAI to Google Gemini

## Overview
The Financial Market Research Agent has been migrated from OpenAI GPT-4 to Google Gemini 1.5 Pro.

## What Changed

### 1. API Key Configuration
**Before (OpenAI):**
```bash
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4
OPENAI_TEMPERATURE=0.7
OPENAI_MAX_TOKENS=2000
```

**After (Google Gemini):**
```bash
GOOGLE_API_KEY=your_google_api_key_here
GEMINI_MODEL=gemini-1.5-pro
GEMINI_TEMPERATURE=0.7
GEMINI_MAX_TOKENS=2000
```

### 2. Dependencies
**Removed:**
- `openai==1.54.0`
- `langchain-openai==0.2.8`

**Added:**
- `google-generativeai==0.3.2`
- `langchain-google-genai==2.0.5`

### 3. Embedding Model
**Before:** `text-embedding-ada-002` (OpenAI)
**After:** `models/embedding-001` (Google Gemini)

## Setup Instructions

### Step 1: Get Google API Key
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the generated API key

### Step 2: Update Environment Variables
Edit your `.env` file and replace:
```bash
# OLD - Remove these
# OPENAI_API_KEY=...
# OPENAI_MODEL=...
# OPENAI_TEMPERATURE=...
# OPENAI_MAX_TOKENS=...

# NEW - Add these
GOOGLE_API_KEY=your_actual_google_api_key_here
GEMINI_MODEL=gemini-1.5-pro
GEMINI_TEMPERATURE=0.7
GEMINI_MAX_TOKENS=2000
```

### Step 3: Reinstall Dependencies
```bash
# Uninstall old packages
pip uninstall openai langchain-openai -y

# Install new packages
pip install -r requirements.txt

# Or install specific packages
pip install google-generativeai==0.3.2 langchain-google-genai==2.0.5
```

### Step 4: Test Configuration
```bash
python3 -m financial_agent.config
```

You should see:
```
✓ All required API keys are configured!

Google Gemini:
  API Key: AIzaSyB...xyz
  Model: gemini-1.5-pro
  Temperature: 0.7
  Max Tokens: 2000
```

### Step 5: Test Tools
```bash
# Test knowledge base
python3 -m financial_agent.data.knowledge_base

# Test document loader
python3 -m financial_agent.data.document_loader
```

## Code Changes

### Configuration Module (`financial_agent/config.py`)
- `OPENAI_API_KEY` → `GOOGLE_API_KEY`
- `OPENAI_MODEL` → `GEMINI_MODEL`
- `OPENAI_TEMPERATURE` → `GEMINI_TEMPERATURE`
- `OPENAI_MAX_TOKENS` → `GEMINI_MAX_TOKENS`

### Knowledge Base (`financial_agent/data/knowledge_base.py`)
- `OpenAIEmbeddings` → `GoogleGenerativeAIEmbeddings`
- `from langchain_openai` → `from langchain_google_genai`
- Embedding model: `text-embedding-ada-002` → `models/embedding-001`

### Main Application (`main.py`)
- Validation checks updated to use `GOOGLE_API_KEY`

## Google Gemini Models

### Available Models:
- **gemini-1.5-pro** (Default) - Most capable model
- **gemini-1.5-flash** - Faster, optimized for speed
- **gemini-pro** - Previous generation

### Embedding Models:
- **models/embedding-001** (Default) - 768 dimensions
- **models/text-embedding-004** - Latest embedding model

## Benefits of Google Gemini

1. **Larger Context Window**: 1M+ tokens vs GPT-4's 128k
2. **Multimodal**: Native support for text, images, audio, video
3. **Cost Effective**: Generally lower pricing than GPT-4
4. **Fast**: Gemini 1.5 Flash is optimized for speed
5. **Free Tier**: Generous free tier for development

## API Rate Limits

### Free Tier:
- 15 requests per minute
- 1 million tokens per minute
- 1,500 requests per day

### Paid Tier:
- 360 requests per minute
- 4 million tokens per minute
- Higher daily limits

## Troubleshooting

### Error: "GOOGLE_API_KEY is required"
**Solution:** Set your Google API key in the `.env` file

### Error: "Module 'google.generativeai' not found"
**Solution:** 
```bash
pip install google-generativeai langchain-google-genai
```

### Error: "Invalid API Key"
**Solution:** 
1. Verify your API key is correct
2. Ensure no extra spaces in `.env` file
3. Regenerate key from Google AI Studio if needed

### Error: "Quota exceeded"
**Solution:**
1. Check usage at [Google AI Studio](https://makersuite.google.com/)
2. Wait for quota reset (if free tier)
3. Upgrade to paid tier if needed

## Migration Checklist

- [ ] Get Google API key from AI Studio
- [ ] Update `.env` file with new configuration
- [ ] Uninstall OpenAI packages
- [ ] Install Google Generative AI packages
- [ ] Run configuration test
- [ ] Test knowledge base functionality
- [ ] Test document loader
- [ ] Update any custom agent code (if applicable)
- [ ] Clear old ChromaDB data (optional, for clean start)
- [ ] Test end-to-end workflow

## Rollback (If Needed)

If you need to rollback to OpenAI:

```bash
# Reinstall OpenAI packages
pip install openai==1.54.0 langchain-openai==0.2.8

# Revert .env changes
# Use git to restore original files:
git checkout .env
git checkout financial_agent/config.py
git checkout financial_agent/data/knowledge_base.py
```

## Support

- **Google Gemini Docs**: https://ai.google.dev/docs
- **LangChain Google GenAI**: https://python.langchain.com/docs/integrations/platforms/google
- **API Key Management**: https://makersuite.google.com/app/apikey

## Next Steps

After successful migration:
1. Test all agent functionalities
2. Monitor API usage and costs
3. Optimize prompts for Gemini if needed
4. Explore Gemini-specific features (multimodal, etc.)
5. Consider using Gemini 1.5 Flash for faster responses

---
**Migration Date**: December 18, 2025  
**Updated By**: Automated Migration Script
