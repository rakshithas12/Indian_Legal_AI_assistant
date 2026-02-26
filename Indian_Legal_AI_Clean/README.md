# Indian Legal AI Assistant

## Quick Start

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set up API key (Choose one method):**

   **Method A: Environment Variable**
   ```bash
   set OPENAI_API_KEY=your_api_key_here
   python app.py
   ```

   **Method B: .env file**
   ```bash
   cp .env.example .env
   # Edit .env file and add your API key
   python app.py
   ```

3. **Run application:**
```bash
python app.py
```

4. **Open browser:** http://localhost:8080

## 🔐 Security Notice

- **Never commit API keys** to version control
- **.env file is ignored** by .gitignore
- **Use .env.example** as template only
- **Keep your API key private**

## Features

- Legal Advice (Multilingual)
- IPC Section Prediction  
- Judgment Summarization
- Document Analysis with OCR
- Voice Input/Output
- 11 Indian Languages Supported

## Requirements

- Python 3.8+
- OpenAI API Key
- Poppler binaries (included)

## File Types Supported

- PDF
- DOCX  
- TXT

## 🚀 GitHub Ready

This project is secure and ready for GitHub upload:
- ✅ No hardcoded API keys
- ✅ Environment variables only
- ✅ Proper .gitignore configured
- ✅ Example .env file provided
