# Postman Testing Guide - Indian Legal AI Assistant Backend

## 🚀 Getting Started

### 1. Start Your Backend Server
```bash
cd c:\Users\User\Desktop\indian_legal_ai_assistant
.venv\Scripts\activate
python app.py
```

**Server will run on:** http://localhost:8080

### 2. Open Postman
- Launch Postman application
- Create new requests for each endpoint below

---

## 📋 API Endpoints to Test

### 🔍 1. Health Check (Easiest - Start Here)
**Purpose:** Verify server is running
```
Method: GET
URL: http://localhost:8080/health
Headers: None
Body: None
```

**Expected Response:**
```json
{
    "status": "healthy",
    "service": "Indian Legal AI Assistant"
}
```

---

### ⚖️ 2. Legal Advice API
**Purpose:** Test legal advice functionality
```
Method: POST
URL: http://localhost:8080/api/legal_advice
Headers: 
    Content-Type: application/json
Body (raw JSON):
{
    "issue": "What are my rights if my landlord is evicting me without notice?",
    "language": "en"
}
```

**Expected Response:**
```json
{
    "advice": "You have legal rights under the Rent Control Act...",
    "relevant_sections": ["Section 106 of Transfer of Property Act"],
    "remedies": ["File civil suit", "Seek legal counsel"],
    "disclaimer": "This is not legal advice..."
}
```

**Test Multilingual:**
```json
{
    "issue": "मेरे मकान मालिक बिना नोटिस के मुझे निकाल रहे हैं, मेरे क्या अधिकार हैं?",
    "language": "hi"
}
```

---

### 🚔 3. IPC Predictor API
**Purpose:** Test IPC section prediction
```
Method: POST
URL: http://localhost:8080/api/ipc_predictor
Headers: 
    Content-Type: application/json
Body (raw JSON):
{
    "facts": "Someone stole my wallet from my pocket while I was in a crowded bus.",
    "language": "en"
}
```

**Expected Response:**
```json
{
    "predicted_sections": ["IPC 379 - Theft"],
    "confidence": 0.85,
    "explanation": "Based on the facts, this appears to be theft...",
    "punishment": "Imprisonment up to 3 years or fine...",
    "disclaimer": "This is AI prediction..."
}
```

---

### ⚖️ 4. Judgment Summarizer API
**Purpose:** Test legal document summarization
```
Method: POST
URL: http://localhost:8080/api/judgment_summarizer
Headers: 
    Content-Type: application/json
Body (raw JSON):
{
    "judgment": "IN THE HIGH COURT OF DELHI... [long legal text]",
    "language": "en"
}
```

**Expected Response:**
```json
{
    "summary": "This case involves a property dispute between...",
    "key_points": ["Property ownership dispute", "Evidence presented"],
    "outcome": "Judgment in favor of plaintiff",
    "disclaimer": "This is AI-generated summary..."
}
```

---

### 📄 5. File to Text Converter API
**Purpose:** Test file upload and OCR functionality
```
Method: POST
URL: http://localhost:8080/api/convert_file_to_text
Headers: 
    Content-Type: multipart/form-data
Body (form-data):
    Key: file, Type: File, Value: [select your PDF/DOCX/TXT file]
```

**Expected Response:**
```json
{
    "text": "Extracted text content from your file...",
    "filename": "your_document.pdf",
    "success": true
}
```

---

### 📝 6. Document Simplifier API
**Purpose:** Test document analysis with file or text
```
Method: POST
URL: http://localhost:8080/api/document_simplifier
Headers: 
    Content-Type: application/json
Body (raw JSON):
{
    "document": "This rental agreement contains complex legal terms...",
    "language": "hi"
}
```

**Expected Response:**
```json
{
    "simplified_text": "यह किराया समझौता जटिल कानूनी शर्तों को सरल बनाता है...",
    "key_terms": ["Rent amount", "Duration", "Termination"],
    "risks": ["High penalty for early termination"],
    "suggestions": ["Negotiate better terms"],
    "disclaimer": "This is not legal advice..."
}
```

---

### 🔊 7. Voice Output API (Optional)
**Purpose:** Test voice output endpoint
```
Method: POST
URL: http://localhost:8080/api/voice_output
Headers: 
    Content-Type: application/json
Body (raw JSON):
{
    "text": "This is a test message",
    "language": "en"
}
```

**Expected Response:**
```json
{
    "message": "Voice output handled by browser TTS",
    "text": "This is a test message"
}
```

---

## 🧪 Testing Scenarios

### ✅ Basic Functionality Tests
1. **Health Check** - Verify server is running
2. **Legal Advice (English)** - Test basic AI response
3. **Legal Advice (Hindi)** - Test multilingual capability
4. **IPC Predictor** - Test legal analysis
5. **File Upload** - Test document processing

### 🔍 Advanced Tests
1. **Error Handling** - Send invalid JSON
2. **Large Text** - Test with long legal documents
3. **File Formats** - Test PDF, DOCX, TXT uploads
4. **Language Support** - Test all 11 languages
5. **Edge Cases** - Empty requests, special characters

### 🚨 Error Response Tests
```json
// Test with missing fields
{
    "issue": ""  // Empty issue
}

// Expected error response:
{
    "error": "Please provide a legal issue"
}
```

---

## 📊 Expected Response Format

All successful responses follow this pattern:
```json
{
    "main_data": "...",
    "additional_info": "...",
    "disclaimer": "This AI-generated content is not legal advice..."
}
```

Error responses:
```json
{
    "error": "Descriptive error message"
}
```

---

## 🔧 Postman Collection Setup

### Create Collection:
1. Open Postman
2. Click "New" → "Collection"
3. Name: "Indian Legal AI Assistant"
4. Add all 7 endpoints as requests

### Environment Variables (Optional):
```
base_url: http://localhost:8080
```

Then use: `{{base_url}}/api/legal_advice`

---

## ✅ Success Criteria

Your backend is working correctly if:
- ✅ Health check returns 200 OK
- ✅ All APIs return JSON responses
- ✅ Legal advice generates relevant content
- ✅ File upload extracts text correctly
- ✅ Multilingual responses work
- ✅ Error handling returns proper messages
- ✅ All responses include disclaimers

---

## 🚨 Troubleshooting

### Common Issues:
1. **Connection Refused** → Server not running
2. **404 Not Found** → Wrong URL or endpoint
3. **400 Bad Request** → Missing required fields
4. **500 Server Error** → Check server logs

### Debug Tips:
- Check server console for errors
- Verify JSON syntax in request body
- Ensure Content-Type headers are correct
- Test with smaller data first

---

## 🎯 College Assignment Tips

For your college assignment, demonstrate:
1. **All 7 endpoints working**
2. **Error handling capabilities**
3. **File upload functionality**
4. **Multilingual support**
5. **Proper JSON responses**
6. **Security considerations** (input validation)

This comprehensive test will show your backend is fully functional! 🏆
