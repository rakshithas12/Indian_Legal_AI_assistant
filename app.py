#!/usr/bin/env python3
"""
Indian Legal AI Assistant - Web Interface
Flask-based web application for hackathon demonstration
"""

from flask import Flask, render_template, request, jsonify, send_file
import os
import json
from werkzeug.utils import secure_filename
import sys

# Import the core assistant
from main_ai import IndianLegalAIAssistant, LegalResponse

# Import translation and speech recognition
TRANSLATOR_AVAILABLE = True
translator = None

def translate_text(text, target_lang, source_lang='en'):
    """Translate text using OpenAI API"""
    if not assistant or not assistant.openai_client or target_lang == source_lang:
        return text
    
    try:
        language_map = {
            'hi': 'Hindi',
            'bn': 'Bengali', 
            'ta': 'Tamil',
            'te': 'Telugu',
            'mr': 'Marathi',
            'gu': 'Gujarati',
            'kn': 'Kannada',
            'ml': 'Malayalam',
            'pa': 'Punjabi',
            'ur': 'Urdu',
            'en': 'English'
        }
        
        target_language = language_map.get(target_lang, target_lang)
        
        response = assistant.openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": f"You are a professional translator. Translate the following text to {target_language}. Only return the translated text, nothing else."},
                {"role": "user", "content": text}
            ],
            max_tokens=2000,
            temperature=0.3
        )
        
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Translation error: {e}")
        return text

print("✅ OpenAI-based translation system initialized")

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'

# Create uploads directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx', 'doc'}

# Initialize the assistant with OpenAI support
# API key is loaded from environment variable for security
openai_api_key = os.getenv('OPENAI_API_KEY')
if not openai_api_key:
    # Fallback for development - remove before production
    print("⚠️ WARNING: No API key found in environment. Set OPENAI_API_KEY for production.")
assistant = IndianLegalAIAssistant(openai_api_key=openai_api_key)

def allowed_file(filename):
    """Check if file has allowed extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Main page - redirect to login"""
    return render_template('login.html')

@app.route('/app')
def app_page():
    """Legal assistant app page"""
    return render_template('index.html')

@app.route('/login')
def login():
    """Login page"""
    return render_template('login.html')

@app.route('/api/legal_advice', methods=['POST'])
def legal_advice():
    """Handle legal advice requests"""
    try:
        data = request.get_json()
        issue = data.get('issue', '')
        target_lang = data.get('language', 'en')
        
        if not issue:
            return jsonify({'error': 'Please describe your legal issue'}), 400
        
        # Translate input to English if needed
        if target_lang != 'en':
            try:
                translated_issue = translate_text(issue, 'en', target_lang)
                print(f"Translated from {target_lang}: {issue} -> {translated_issue}")
                issue = translated_issue
            except Exception as e:
                print(f"Translation error: {e}")
                # Continue with original text if translation fails
        
        # Get response from assistant
        response = assistant._analyze_legal_issue(issue)
        
        # Translate response to target language if needed
        if target_lang != 'en':
            try:
                translated_response = translate_text(response['content'], target_lang, 'en')
                response['content'] = translated_response
                print(f"Response translated to {target_lang}")
                
                # Also translate sections and remedies
                if response.get('sections'):
                    translated_sections = []
                    for section in response['sections']:
                        translated_section = translate_text(section, target_lang, 'en')
                        translated_sections.append(translated_section)
                    response['sections'] = translated_sections
                
                if response.get('remedies'):
                    translated_remedies = []
                    for remedy in response['remedies']:
                        translated_remedy = translate_text(remedy, target_lang, 'en')
                        translated_remedies.append(translated_remedy)
                    response['remedies'] = translated_remedies
                    
            except Exception as e:
                print(f"Response translation error: {e}")
                # Continue with English response if translation fails
        
        return jsonify({
            'success': True,
            'response': response['content'],
            'sections': response.get('sections', []),
            'remedies': response.get('remedies', []),
            'ai_enhanced': response.get('ai_enhanced', False)
        })
        
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/ipc_predictor', methods=['POST'])
def ipc_predictor():
    """Handle IPC prediction requests"""
    try:
        data = request.get_json()
        facts = data.get('facts', '')
        target_lang = data.get('language', 'en')
        
        if not facts:
            return jsonify({'error': 'Please provide the facts of the case'}), 400
        
        # Translate input to English if needed
        if target_lang != 'en':
            try:
                translated_facts = translate_text(facts, 'en', target_lang)
                print(f"Translated from {target_lang}: {facts} -> {translated_facts}")
                facts = translated_facts
            except Exception as e:
                print(f"Translation error: {e}")
                # Continue with original text if translation fails
        
        # Get prediction from assistant
        prediction = assistant._predict_ipc_sections(facts)
        
        # Translate response to target language if needed
        if target_lang != 'en':
            try:
                translated_response = translate_text(prediction['content'], target_lang, 'en')
                prediction['content'] = translated_response
                print(f"Response translated to {target_lang}")
            except Exception as e:
                print(f"Response translation error: {e}")
                # Continue with English response if translation fails
        
        return jsonify({
            'success': True,
            'response': prediction['content'],
            'sections': prediction.get('sections', [])
        })
        
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/judgment_summarizer', methods=['POST'])
def judgment_summarizer():
    """Handle judgment summarizer requests"""
    try:
        data = request.get_json()
        judgment = data.get('judgment', '')
        target_lang = data.get('language', 'en')
        
        if not judgment:
            return jsonify({'error': 'Please provide the judgment text'}), 400
        
        # Translate input to English if needed
        if target_lang != 'en':
            try:
                translated_judgment = translate_text(judgment, 'en', target_lang)
                print(f"Translated from {target_lang}: {judgment[:100]}... -> {translated_judgment[:100]}...")
                judgment = translated_judgment
            except Exception as e:
                print(f"Translation error: {e}")
                # Continue with original text if translation fails
        
        # Get summary from assistant
        summary = assistant._summarize_judgment(judgment)
        
        # Translate response to target language if needed
        if target_lang != 'en':
            try:
                translated_response = translate_text(summary, target_lang, 'en')
                summary = translated_response
                print(f"Response translated to {target_lang}")
            except Exception as e:
                print(f"Response translation error: {e}")
                # Continue with English response if translation fails
        
        return jsonify({
            'success': True,
            'response': summary
        })
        
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/convert_file_to_text', methods=['POST'])
def convert_file_to_text():
    """Convert any uploaded file to text using OCR"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Extract text from file
        document = ''
        
        try:
            if filename.endswith('.txt'):
                with open(filepath, 'r', encoding='utf-8') as f:
                    document = f.read()
            elif filename.endswith('.pdf'):
                # Convert PDF to text with OCR
                try:
                    import PyPDF2
                    with open(filepath, 'rb') as f:
                        pdf_reader = PyPDF2.PdfReader(f)
                        document = ''
                        for page_num, page in enumerate(pdf_reader.pages):
                            try:
                                text = page.extract_text()
                                if text and text.strip():
                                    document += text + '\n'
                            except Exception as page_error:
                                print(f"Error reading page {page_num}: {page_error}")
                                continue
                        
                        if not document.strip():
                            # Use OCR for PDF
                            try:
                                import pytesseract
                                from PIL import Image
                                import pdf2image
                                print("Attempting OCR text extraction...")
                                # Only process first 3 pages for speed
                                images = pdf2image.convert_from_path(filepath, dpi=150, output_folder=None, first_page=1, last_page=3, fmt='jpg')
                                document = ''
                                for i, image in enumerate(images):
                                    try:
                                        text = pytesseract.image_to_string(image, lang='eng')
                                        if text.strip():
                                            document += f"Page {i+1}:\n{text}\n\n"
                                    except Exception as ocr_error:
                                        print(f"OCR error on page {i}: {ocr_error}")
                                        continue
                                print(f"OCR processed {len(images)} pages for speed")
                                print(f"OCR text length: {len(document)} characters")
                                print(f"OCR text preview: {document[:200]}...")
                            except ImportError:
                                document = "OCR not available. Please convert PDF to text file."
                            except Exception as ocr_error:
                                document = f"OCR failed: {str(ocr_error)}"
                            except ImportError:
                                document = "OCR not available. Please convert PDF to text file."
                            except Exception as ocr_error:
                                document = f"OCR failed: {str(ocr_error)}"
                                
                except Exception as pdf_error:
                    document = f"PDF processing error: {str(pdf_error)}"
                    
            elif filename.endswith(('.docx', '.doc')):
                import docx
                doc = docx.Document(filepath)
                document = '\n'.join([paragraph.text for paragraph in doc.paragraphs])
            else:
                document = "Unsupported file type"
                
        except Exception as e:
            document = f"Error processing file: {str(e)}"
        
        # Clean up
        try:
            os.remove(filepath)
        except:
            pass
        
        return jsonify({
            'success': True,
            'text': document,
            'filename': filename
        })
        
    except Exception as e:
        return jsonify({'error': f'Conversion failed: {str(e)}'}), 400

@app.route('/api/document_simplifier', methods=['POST'])
def document_simplifier():
    """Handle document simplification requests"""
    try:
        document = ''
        target_lang = 'en'
        
        # Check if file was uploaded
        if 'file' in request.files:
            file = request.files['file']
            if file.filename != '':
                if file and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    
                    # Extract text from file
                    try:
                        if filename.endswith('.txt'):
                            with open(filepath, 'r', encoding='utf-8') as f:
                                document = f.read()
                        elif filename.endswith('.pdf'):
                            try:
                                # Convert PDF to text automatically
                                import PyPDF2
                                with open(filepath, 'rb') as f:
                                    pdf_reader = PyPDF2.PdfReader(f)
                                    document = ''
                                    # Only process first 10 pages for speed
                                    max_pages = min(10, len(pdf_reader.pages))
                                    for page_num, page in enumerate(pdf_reader.pages[:max_pages]):
                                        try:
                                            text = page.extract_text()
                                            if text and text.strip():
                                                document += text + '\n'
                                        except Exception as page_error:
                                            print(f"Error reading page {page_num}: {page_error}")
                                            continue
                                    
                                    print(f"Processed {max_pages} pages for faster conversion")
                                    
                            except Exception as pdf_error:
                                print(f"PDF processing error: {pdf_error}")
                                return jsonify({'error': f'Error processing PDF: {str(pdf_error)}'}), 400
                        elif filename.endswith(('.docx', '.doc')):
                            import docx
                            doc = docx.Document(filepath)
                            document = '\n'.join([paragraph.text for paragraph in doc.paragraphs])
                            print(f"Successfully extracted {len(document)} characters from DOCX")
                            print(f"Document preview: {document[:200]}...")
                    except Exception as e:
                        print(f"Error reading file: {e}")
                        return jsonify({'error': f'Error reading file: {str(e)}'}), 400
                else:
                    print("File type not supported")
                    return jsonify({'error': 'File type not supported'}), 400
        
        # Also check for JSON data (for text input) - ONLY if no file was processed
        if request.content_type and 'application/json' in request.content_type and not document:
            try:
                data = request.get_json()
                document = data.get('document', document)  # Use text from JSON if no file
                target_lang = data.get('language', 'en')
            except Exception as json_error:
                pass  # If JSON parsing fails, continue with file data
        elif request.form and not document:
            # Handle form data
            target_lang = request.form.get('language', 'en')
            if not document and 'document' in request.form:
                document = request.form.get('document', '')
        
        if not document:
            return jsonify({'error': 'Please provide the document text or upload a file'}), 400
        
        # Translate input to English if needed
        if target_lang != 'en':
            try:
                translated_document = translate_text(document, 'en', target_lang)
                print(f"Translated from {target_lang}: {document[:100]}... -> {translated_document[:100]}...")
                document = translated_document
            except Exception as e:
                print(f"Translation error: {e}")
                # Continue with original text if translation fails
        
        # Get simplified document from assistant
        simplified = assistant._simplify_document(document)
        
        # Translate response to target language if needed
        if target_lang != 'en':
            try:
                translated_response = translate_text(simplified, target_lang, 'en')
                simplified = translated_response
                print(f"Response translated to {target_lang}")
            except Exception as e:
                print(f"Response translation error: {e}")
                # Continue with English response if translation fails
        
        return jsonify({
            'success': True,
            'response': simplified
        })
        
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/voice_output', methods=['POST'])
def voice_output():
    """Generate voice output (placeholder for browser TTS)"""
    try:
        data = request.get_json()
        text = data.get('text', '')
        language = data.get('language', 'english')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        # For web demo, we'll return the text for browser TTS
        # In production, you could use a cloud TTS service
        return jsonify({
            'success': True,
            'text': text,
            'language': language,
            'message': 'Use browser text-to-speech for voice output'
        })
        
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/demo')
def demo():
    """Demo page with sample data"""
    return render_template('demo.html')

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'Indian Legal AI Assistant'})

# Add manual file reading method for web interface
def add_manual_file_reading():
    """Add manual file reading to assistant for web use"""
    def _read_document_file_manual(self, file_path):
        """Read document from file (web version)"""
        try:
            file_ext = os.path.splitext(file_path)[1].lower()
            
            if file_ext == '.txt':
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            elif file_ext == '.pdf':
                return self._read_pdf(file_path)
            elif file_ext in ['.docx', '.doc']:
                return self._read_docx(file_path)
            else:
                return f"Unsupported format: {file_ext}"
                
        except Exception as e:
            return f"Error reading file: {e}"
    
    # Add method to assistant class
    IndianLegalAIAssistant._read_document_file_manual = _read_document_file_manual

# Add the manual file reading method
add_manual_file_reading()

if __name__ == '__main__':
    print("🚀 Starting Indian Legal AI Assistant...")
    print("🌍 Multilingual Support: Enabled")
    print("🤖 AI Enhancement: OpenAI GPT-4 Mini")
    print("🎤 Voice Input: Supported")
    print("📱 Web Interface: Loading...")
    print("="*50)
    print("🌐 Server will be available at: http://localhost:8080")
    print("="*50)
    
    app.run(debug=True, host='0.0.0.0', port=8080)
