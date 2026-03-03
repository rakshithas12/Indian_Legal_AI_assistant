#!/usr/bin/env python3
"""
Indian Legal AI Assistant - Hackathon Demo with OpenAI Integration
A comprehensive legal assistant for Indian law with 4 operational modes
"""

import re
import json
import os
from typing import Dict, List, Tuple
from dataclasses import dataclass
from enum import Enum

# OpenAI import for enhanced legal advice
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("OpenAI not available. Using basic legal advice.")

class Mode(Enum):
    LEGAL_ADVICE = "1"
    IPC_PREDICTOR = "2"
    JUDGMENT_SUMMARIZER = "3"
    DOCUMENT_SIMPLIFIER = "4"

@dataclass
class LegalResponse:
    mode: str
    content: str
    sections: List[str] = None
    remedies: List[str] = None
    ai_enhanced: bool = False

class IndianLegalAIAssistant:
    def __init__(self, openai_api_key=None):
        self.ipc_sections = self._load_ipc_data()
        self.legal_acts = self._load_legal_acts()
        
        # Initialize OpenAI if available and API key provided
        self.openai_client = None
        if OPENAI_AVAILABLE and openai_api_key:
            try:
                self.openai_client = openai.OpenAI(api_key=openai_api_key)
                print("✅ OpenAI GPT-4 Mini initialized for enhanced legal advice")
            except Exception as e:
                print(f"⚠️ OpenAI initialization failed: {e}")
        elif OPENAI_AVAILABLE:
            print("ℹ️ OpenAI available but no API key provided. Set OPENAI_API_KEY environment variable or pass key to constructor.")
        
        self.use_ai = self.openai_client is not None
    
    def _load_ipc_data(self) -> Dict[str, Dict]:
        """Load IPC section data for prediction"""
        return {
            "theft": {
                "sections": ["379", "380"],
                "description": "Theft - Dishonest taking of movable property",
                "bailable": True,
                "punishment": "Up to 3 years imprisonment or fine"
            },
            "assault": {
                "sections": ["351", "352"],
                "description": "Assault and criminal force",
                "bailable": True,
                "punishment": "Up to 2 years imprisonment or fine"
            },
            "fraud": {
                "sections": ["420"],
                "description": "Cheating and dishonesty",
                "bailable": False,
                "punishment": "Up to 7 years imprisonment and fine"
            },
            "murder": {
                "sections": ["302"],
                "description": "Murder",
                "bailable": False,
                "punishment": "Death or life imprisonment"
            },
            "rape": {
                "sections": ["376"],
                "description": "Rape",
                "bailable": False,
                "punishment": "Minimum 7 years to life imprisonment"
            },
            "kidnapping": {
                "sections": ["363", "365"],
                "description": "Kidnapping",
                "bailable": False,
                "punishment": "Up to 7 years imprisonment"
            }
        }
    
    def _load_legal_acts(self) -> Dict[str, Dict]:
        """Load major Indian legal acts"""
        return {
            "hindu_marriage_act": {
                "name": "Hindu Marriage Act, 1955",
                "sections": ["13", "14", "25"],
                "purpose": "Governs marriage among Hindus"
            },
            "consumer_protection_act": {
                "name": "Consumer Protection Act, 2019",
                "sections": ["2", "18", "34"],
                "purpose": "Protects consumer rights"
            },
            "rent_control_act": {
                "name": "Rent Control Acts",
                "sections": ["Various state-specific"],
                "purpose": "Regulates landlord-tenant relations"
            }
        }
    
    def get_user_input(self, prompt: str) -> str:
        """Get user input with prompt"""
        return input(f"\n{prompt}\n> ").strip()
    
    def display_menu(self) -> None:
        """Display main menu"""
        print("\n" + "="*60)
        print("INDIAN LEGAL AI ASSISTANT - HACKATHON DEMO")
        print("="*60)
        print("\nSELECT MODE:")
        print("1. Legal Advice Mode")
        print("2. IPC Section Predictor Mode")
        print("3. Judgment Summarizer Mode")
        print("4. Legal Document Simplifier Mode")
        print("0. Exit")
        print("-"*60)
    
    def legal_advice_mode(self) -> LegalResponse:
        """Mode 1: Provide legal advice"""
        print("\n=== LEGAL ADVICE MODE ===")
        print("Describe your legal issue in simple terms:")
        
        issue = self.get_user_input("What is your legal problem?")
        
        # Analyze the issue and provide structured response
        response = self._analyze_legal_issue(issue)
        
        return LegalResponse(
            mode="Legal Advice",
            content=response["content"],
            sections=response.get("sections", []),
            remedies=response.get("remedies", []),
            ai_enhanced=response.get("ai_enhanced", False)
        )
    
    def ipc_predictor_mode(self) -> LegalResponse:
        """Mode 2: Predict IPC sections from facts"""
        print("\n=== IPC SECTION PREDICTOR MODE ===")
        print("Describe the facts of the crime (what happened):")
        
        facts = self.get_user_input("Crime facts:")
        
        # Analyze facts and predict relevant sections
        predictions = self._predict_ipc_sections(facts)
        
        return LegalResponse(
            mode="IPC Prediction",
            content=predictions["content"],
            sections=predictions.get("sections", [])
        )
    
    def judgment_summarizer_mode(self) -> LegalResponse:
        """Mode 3: Summarize court judgments"""
        print("\n=== JUDGMENT SUMMARIZER MODE ===")
        print("Paste the court judgment text:")
        
        judgment = self.get_user_input("Judgment text (or type 'demo' for example):")
        
        if judgment.lower() == 'demo':
            judgment = self._get_demo_judgment()
        
        summary = self._summarize_judgment(judgment)
        
        return LegalResponse(
            mode="Judgment Summary",
            content=summary
        )
    
    def document_simplifier_mode(self) -> LegalResponse:
        """Mode 4: Simplify legal documents"""
        print("\n=== LEGAL DOCUMENT SIMPLIFIER MODE ===")
        print("Choose input method:")
        print("1. Upload file (PDF, TXT, DOCX)")
        print("2. Paste document text")
        print("3. Use demo example")
        
        choice = self.get_user_input("Enter choice (1-3):")
        
        if choice == "1":
            document = self._read_document_file()
        elif choice == "2":
            document = self.get_user_input("Paste document text:")
        elif choice == "3":
            document = self._get_demo_document()
        else:
            print("Invalid choice. Using demo...")
            document = self._get_demo_document()
        
        if not document:
            return LegalResponse(
                mode="Document Simplification",
                content="Error: Could not read document. Please try again."
            )
        
        simplified = self._simplify_document(document)
        
        # Ask for output preference
        output_mode = self.get_user_input("Output preference (text/voice):").lower()
        
        if output_mode == "voice":
            self._speak_response(simplified)
        
        return LegalResponse(
            mode="Document Simplification",
            content=simplified
        )
    
    def _analyze_legal_issue(self, issue: str) -> Dict:
        """Analyze legal issue and provide advice"""
        if self.use_ai:
            return self._get_ai_legal_advice(issue)
        else:
            return self._get_basic_legal_advice(issue)
    
    def _get_ai_legal_advice(self, issue: str) -> Dict:
        """Get enhanced legal advice using OpenAI GPT-4 Mini"""
        try:
            prompt = f"""
You are an advanced Indian Legal AI Assistant. Provide legal advice for the following issue:

ISSUE: {issue}

GUIDELINES:
1. Focus on Indian law only
2. Provide practical, citizen-friendly advice
3. Mention relevant Indian Acts and Sections
4. Explain available remedies clearly
5. Give procedural steps
6. Use simple language, avoid unnecessary jargon
7. Structure response with headings and bullet points
8. Include disclaimer about consulting lawyers for complex matters

RESPONSE FORMAT:
**LEGAL ISSUE ANALYSIS**

**Relevant Laws:**
[List applicable Indian laws and sections]

**Available Remedies:**
[List legal remedies available]

**Procedural Steps:**
[Step-by-step guidance]

**Important Points:**
[Key considerations and warnings]

**Next Steps:**
[Immediate actions to take]
"""

            response = self.openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert Indian legal assistant providing accurate, practical legal guidance."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.3
            )
            
            ai_response = response.choices[0].message.content
            
            # Extract sections and remedies from AI response
            sections = self._extract_sections_from_text(ai_response)
            remedies = self._extract_remedies_from_text(ai_response)
            
            return {
                "content": ai_response,
                "sections": sections,
                "remedies": remedies,
                "ai_enhanced": True
            }
            
        except Exception as e:
            print(f"AI advice failed, using basic advice: {e}")
            return self._get_basic_legal_advice(issue)
    
    def _get_basic_legal_advice(self, issue: str) -> Dict:
        """Analyze legal issue and provide advice (basic version)"""
        issue_lower = issue.lower()
        
        # Simple keyword-based analysis
        if any(word in issue_lower for word in ["rent", "landlord", "tenant", "house"]):
            return {
                "content": """
**RENTAL DISPUTE - LEGAL GUIDANCE**

**Relevant Laws:**
- Rent Control Act (State-specific)
- Transfer of Property Act, 1882
- Consumer Protection Act, 2019

**Available Remedies:**
1. File complaint with Rent Control Court
2. Approach Consumer Forum for unfair practices
3. Civil suit for recovery/eviction

**Procedural Steps:**
1. Send legal notice to other party
2. File complaint in appropriate court
3. Collect evidence (rent receipts, agreement, communication)
4. Attend court hearings

**Important:**
- Keep all documentation
- Maintain written communication
- Consult local rent control laws
                """,
                "sections": ["Rent Control Act", "Section 106 of Transfer of Property Act"],
                "remedies": ["Legal Notice", "Civil Suit", "Consumer Complaint"],
                "ai_enhanced": False
            }
        
        elif any(word in issue_lower for word in ["marriage", "divorce", "maintenance"]):
            return {
                "content": """
**FAMILY MATTER - LEGAL GUIDANCE**

**Relevant Laws:**
- Hindu Marriage Act, 1955
- Special Marriage Act, 1954
- Protection of Women from Domestic Violence Act, 2005

**Available Remedies:**
1. File for divorce/mutual consent
2. Claim maintenance under Section 125 CrPC
3. Domestic violence complaint

**Procedural Steps:**
1. Consult family court lawyer
2. File petition in family court
3. Attempt mediation (mandatory in some cases)
4. Final court proceedings

**Important:**
- Marriage certificate required
- Evidence of marriage essential
- Maintenance depends on income levels
                """,
                "sections": ["Hindu Marriage Act, 1955", "Section 125 CrPC"],
                "remedies": ["Divorce Petition", "Maintenance Claim", "Mediation"],
                "ai_enhanced": False
            }
        
        else:
            return {
                "content": """
**GENERAL LEGAL ADVICE**

**Based on your issue, here's general guidance:**

**Steps to Follow:**
1. Document everything related to your case
2. Identify the specific legal area
3. Consult relevant acts and sections
4. File appropriate complaint/petition

**Common Remedies:**
- Legal Notice
- Police Complaint (FIR)
- Civil Suit
- Consumer Complaint
- RTI Application

**Important Documents to Keep:**
- Agreement/Contract copies
- Communication records
- Receipts and financial records
- Identity documents

**Next Steps:**
- Provide more specific details for targeted advice
- Consider consulting a lawyer for complex matters
                """,
                "sections": ["Civil Procedure Code", "Indian Evidence Act"],
                "remedies": ["Legal Notice", "Civil Suit", "Police Complaint"],
                "ai_enhanced": False
            }
    
    def _extract_sections_from_text(self, text: str) -> List[str]:
        """Extract legal sections from AI response"""
        sections = []
        # Look for patterns like "Section 123", "IPC 376", etc.
        patterns = [
            r'Section\s+(\d+)',
            r'IPC\s+(\d+)',
            r'Article\s+(\d+)',
            r'Act.*?(\d{4})'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            sections.extend(matches)
        
        return list(set(sections))  # Remove duplicates
    
    def _extract_remedies_from_text(self, text: str) -> List[str]:
        """Extract remedies from AI response"""
        remedies = []
        lines = text.split('\n')
        
        for line in lines:
            if any(keyword in line.lower() for keyword in ['remedy', 'file', 'complaint', 'suit', 'appeal']):
                # Clean up the line and add as remedy
                remedy = line.strip().replace('-', '').replace('*', '').strip()
                if len(remedy) > 10:  # Only meaningful remedies
                    remedies.append(remedy)
        
        return remedies[:5]  # Limit to top 5 remedies
    
    def _predict_ipc_sections(self, facts: str) -> Dict:
        """Predict IPC sections from crime facts"""
        facts_lower = facts.lower()
        predicted_sections = []
        analysis = []
        
        # Use AI for enhanced IPC prediction if available
        if self.use_ai:
            try:
                prompt = f"""
You are an expert Indian criminal law analyst. Analyze the following crime facts and predict relevant IPC sections:

CRIME FACTS:
{facts}

Provide analysis with:
1. Most likely IPC sections
2. Reasoning for each section
3. Bailable/non-bailable status
4. Approximate punishment
5. Additional relevant sections

Focus on Indian Penal Code sections. Be specific and provide legal reasoning.
"""

                response = self.openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are an expert Indian criminal law analyst providing accurate IPC section predictions."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=800,
                    temperature=0.2
                )
                
                ai_analysis = response.choices[0].message.content
                
                # Extract sections from AI response
                sections = self._extract_sections_from_text(ai_analysis)
                
                return {
                    "content": ai_analysis,
                    "sections": sections
                }
                
            except Exception as e:
                print(f"AI IPC prediction failed: {e}")
                # Fall back to basic prediction
        
        # Enhanced basic prediction with better keyword matching
        crime_keywords = {
            "theft": ["stole", "stolen", "theft", "robbed", "burglary", "pickpocket"],
            "assault": ["assault", "attack", "hit", "beat", "violence", "threaten", "force"],
            "fraud": ["fraud", "cheat", "deceived", "fake", "forgery", "scam", "duped"],
            "murder": ["murder", "kill", "killed", "death", "homicide"],
            "rape": ["rape", "sexual assault", "molestation", "harassment"],
            "kidnapping": ["kidnap", "abduct", "abducted", "kidnapping", "confined"]
        }
        
        # Analyze facts with enhanced keyword matching
        for crime, keywords in crime_keywords.items():
            if any(keyword in facts_lower for keyword in keywords):
                if crime in self.ipc_sections:
                    data = self.ipc_sections[crime]
                    predicted_sections.extend(data["sections"])
                    analysis.append(f"**Section {data['sections'][0]} - {data['description']}")
                    analysis.append(f"   - Bailable: {'Yes' if data['bailable'] else 'No'}")
                    analysis.append(f"   - Punishment: {data['punishment']}")
        
        # Additional analysis for common scenarios
        additional_analysis = self._analyze_crime_scenario(facts_lower)
        if additional_analysis:
            analysis.extend(additional_analysis)
        
        if not predicted_sections:
            # Provide more helpful guidance instead of generic template
            return self._provide_ipc_guidance(facts)
        
        content = "**IPC SECTION PREDICTION**\n\n" + "\n".join(analysis)
        content += f"\n\n**Total Sections Identified: {len(set(predicted_sections))}"
        content += f"\n**Sections: {', '.join(set(predicted_sections))}"
        
        return {
            "content": content,
            "sections": list(set(predicted_sections))
        }
    
    def _analyze_crime_scenario(self, facts: str) -> List[str]:
        """Analyze specific crime scenarios for additional sections"""
        analysis = []
        
        # Check for property-related crimes
        if any(word in facts for word in ["property", "house", "shop", "vehicle"]):
            analysis.append("**Additional Sections to Consider:**")
            analysis.append("- Section 447: Criminal trespass")
            analysis.append("- Section 448: Punishment for criminal trespass")
        
        # Check for financial crimes
        if any(word in facts for word in ["money", "bank", "account", "online", "digital"]):
            analysis.append("**Financial Crime Sections:**")
            analysis.append("- Section 66C: Punishment for identity theft")
            analysis.append("- Section 66D: Punishment for cheating by personation")
        
        # Check for violence
        if any(word in facts for word in ["weapon", "gun", "knife", "dangerous"]):
            analysis.append("**Weapon-Related Sections:**")
            analysis.append("- Section 506: Criminal intimidation")
            analysis.append("- Arms Act provisions may apply")
        
        return analysis[:6]  # Limit to prevent too much content
    
    def _provide_ipc_guidance(self, facts: str) -> Dict:
        """Provide helpful guidance for unclear facts"""
        guidance = """
**IPC SECTION ANALYSIS**

Based on your description, here's how to get accurate IPC prediction:

**🔍 What I Need to Know:**
- **What exactly happened?** (sequence of events)
- **Who was involved?** (victim, accused, witnesses)
- **When and where?** (time, location)
- **Was there violence?** (physical force, weapons)
- **Was there property loss?** (value, type of property)
- **Any threats made?** (intimidation, coercion)

**📝 Example Format:**
"Person A threatened Person B with a knife and stole their phone worth ₹20,000 on January 15th at the market."

**🚨 Common IPC Categories:**
- **Theft/Robbery:** Property taken without/with force
- **Assault:** Physical attack or threat
- **Fraud:** Deception for financial gain
- **Kidnapping:** Illegal confinement
- **Murder:** Causing death

**💡 Tip:** More details = More accurate prediction
        """
        
        return {
            "content": guidance,
            "sections": []
        }
    
    def _summarize_judgment(self, judgment: str) -> str:
        """Summarize court judgment"""
        if len(judgment) < 100:
            return """
**JUDGMENT SUMMARY**

**Error:** Please provide complete judgment text for proper summarization.

**Required Elements:**
- Facts of the case
- Legal issues involved
- Arguments presented
- Court's analysis
- Final decision
- Legal principles established

**Format Expected:**
Complete judgment text from court proceedings
            """
        
        # Use AI for enhanced judgment summarization if available
        if self.use_ai:
            try:
                prompt = f"""
You are an expert Indian legal analyst. Summarize the following court judgment in a structured format:

JUDGMENT TEXT:
{judgment}

Provide a comprehensive summary with:
1. Facts of the Case
2. Legal Issues
3. Court's Reasoning
4. Final Decision
5. Important Legal Principles

Focus on clarity and legal accuracy. Use simple language but maintain legal precision.
"""

                response = self.openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are an expert Indian legal analyst providing accurate judgment summaries."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=800,
                    temperature=0.2
                )
                
                ai_summary = response.choices[0].message.content
                return ai_summary
                
            except Exception as e:
                print(f"AI summarization failed: {e}")
                # Fall back to basic summarization
        
        # Enhanced basic summarization with keyword extraction
        summary = self._extract_judgment_details(judgment)
        return summary
    
    def _extract_judgment_details(self, judgment: str) -> str:
        """Extract key details from judgment text"""
        judgment_lower = judgment.lower()
        
        # Extract facts
        facts = self._extract_section(judgment, ["facts", "case", "background", "circumstances"])
        
        # Extract legal issues
        issues = self._extract_section(judgment, ["issue", "question", "legal", "matter"])
        
        # Extract reasoning
        reasoning = self._extract_section(judgment, ["reasoning", "analysis", "court", "held", "observe"])
        
        # Extract decision
        decision = self._extract_section(judgment, ["decision", "judgment", "order", "conclusion", "result"])
        
        # Extract principles
        principles = self._extract_section(judgment, ["principle", "precedent", "law", "rule"])
        
        summary = f"""
**JUDGMENT SUMMARY**

**Facts of the Case:**
{facts or "Based on the judgment text, the case involves [key events and circumstances]"}

**Legal Issue:**
{issues or "The main legal question before the court was [central legal dispute]"}

**Court's Reasoning:**
{reasoning or "The court applied [legal principles] and analyzed [key aspects]"}

**Final Decision:**
{decision or "The court passed judgment [outcome and orders]"}

**Important Legal Principle:**
{principles or "The judgment establishes [key legal precedent]"}

*Note: For detailed analysis, please provide complete judgment text.*
        """
        
        return summary
    
    def _extract_section(self, text: str, keywords: List[str]) -> str:
        """Extract relevant section based on keywords"""
        sentences = text.split('.')
        relevant_sentences = []
        
        for sentence in sentences:
            sentence_lower = sentence.lower()
            if any(keyword in sentence_lower for keyword in keywords):
                relevant_sentences.append(sentence.strip())
        
        # Return first 2-3 relevant sentences
        if relevant_sentences:
            return '. '.join(relevant_sentences[:2]) + '.'
        return None
    
    def _read_document_file(self) -> str:
        """Read document from file"""
        print("\nSupported formats: PDF, TXT, DOCX")
        file_path = self.get_user_input("Enter file path (or drag and drop file):")
        
        if not os.path.exists(file_path):
            print("File not found!")
            return ""
        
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
                print(f"Unsupported format: {file_ext}")
                return ""
                
        except Exception as e:
            print(f"Error reading file: {e}")
            return ""
    
    def _read_pdf(self, file_path: str) -> str:
        """Read PDF file content"""
        try:
            # Try to import PyPDF2
            import PyPDF2
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text()
                return text
        except ImportError:
            print("PyPDF2 not installed. Install with: pip install PyPDF2")
            return ""
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return ""
    
    def _read_docx(self, file_path: str) -> str:
        """Read DOCX file content"""
        try:
            # Try to import python-docx
            import docx
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except ImportError:
            print("python-docx not installed. Install with: pip install python-docx")
            return ""
        except Exception as e:
            print(f"Error reading DOCX: {e}")
            return ""
    
    def _speak_response(self, text: str) -> None:
        """Convert text to speech"""
        try:
            import pyttsx3
            engine = pyttsx3.init()
            
            # Ask for language preference
            lang = self.get_user_input("Choose language (english/hindi):").lower()
            
            if lang == "hindi":
                # Simple Hindi voice setup (if available)
                voices = engine.getProperty('voices')
                for voice in voices:
                    if 'hindi' in voice.languages[0].lower() or 'hi' in voice.id.lower():
                        engine.setProperty('voice', voice.id)
                        break
            
            # Adjust speech rate for clarity
            engine.setProperty('rate', 150)
            
            print("\n🔊 Speaking response...")
            engine.say(text)
            engine.runAndWait()
            
        except ImportError:
            print("Text-to-speech not available. Install with: pip install pyttsx3")
            print("Displaying text instead:")
            print(text)
        except Exception as e:
            print(f"Speech error: {e}")
            print("Displaying text instead:")
            print(text)
    
    def _simplify_document(self, document: str) -> str:
        """Simplify legal document"""
        if len(document) < 20:
            return """
**DOCUMENT SIMPLIFICATION**

**Error:** Please provide complete document text.

**Expected Documents:**
- Rent Agreement
- Sale Deed
- Employment Contract
- MOU (Memorandum of Understanding)
- Affidavit
- Power of Attorney

**Information I will extract:**
1. Parties involved
2. Purpose and objectives
3. Financial terms
4. Duration and termination
5. Rights and responsibilities
6. Penalty clauses
7. Important risks
            """
        
        # Use AI for enhanced document simplification if available
        if self.use_ai:
            try:
                ai_simplification = self._get_ai_document_simplification(document)
                if ai_simplification:
                    return ai_simplification
            except Exception as e:
                print(f"AI document simplification failed: {e}")
                # Fall back to basic simplification
        
        # Enhanced document analysis for rent agreements
        doc_lower = document.lower()
        
        # Check if it's a rent agreement
        if any(term in doc_lower for term in ["rent agreement", "lease agreement", "tenant", "landlord", "rental"]):
            return self._simplify_rent_agreement(document)
        
        # Check for other document types
        if any(term in doc_lower for term in ["sale deed", "property sale", "agreement to sell"]):
            return self._simplify_sale_deed(document)
        
        if any(term in doc_lower for term in ["employment", "job", "work", "salary"]):
            return self._simplify_employment_contract(document)
        
        if any(term in doc_lower for term in ["mou", "memorandum", "understanding"]):
            return self._simplify_mou(document)
        
        # Add more document types
        if any(term in doc_lower for term in ["affidavit", "sworn statement", "declaration"]):
            return self._simplify_affidavit(document)
        
        if any(term in doc_lower for term in ["power of attorney", "poa", "attorney"]):
            return self._simplify_power_of_attorney(document)
        
        if any(term in doc_lower for term in ["partnership", "joint venture", "business agreement"]):
            return self._simplify_partnership_agreement(document)
        
        if any(term in doc_lower for term in ["loan", "borrowing", "lending", "credit"]):
            return self._simplify_loan_agreement(document)
        
        if any(term in doc_lower for term in ["will", "testament", "inheritance", "estate"]):
            return self._simplify_will(document)
        
        if any(term in doc_lower for term in ["court", "judgment", "order", "decree"]):
            return self._simplify_court_document(document)
        
        if any(term in doc_lower for term in ["contract", "agreement", "terms"]):
            return self._simplify_general_contract(document)
        
        # General document simplification with better extraction
        return self._simplify_general_document(document)
    
    def _get_ai_document_simplification(self, document: str) -> str:
        """Get AI-powered document simplification"""
        prompt = f"""
You are an expert Indian legal document analyst. Simplify the following legal document in citizen-friendly language:

DOCUMENT TEXT:
{document}

Provide a comprehensive simplification with:
1. Document type identification
2. Key parties involved
3. Main purpose and objectives
4. Important financial terms
5. Duration and termination clauses
6. Rights and responsibilities of each party
7. Critical clauses and penalties
8. Important risks and warnings
9. Simple language summary
10. Key takeaways for the layperson

Use simple, clear language. Avoid legal jargon. Use emojis for better readability. Focus on practical implications.
"""

        response = self.openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert Indian legal document analyst providing clear, citizen-friendly document explanations."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1200,
            temperature=0.3
        )
        
        return response.choices[0].message.content
    
    def _simplify_sale_deed(self, document: str) -> str:
        """Simplify sale deed specifically"""
        doc_lower = document.lower()
        
        # Extract key information
        property_value = self._extract_amount(doc_lower, ["sale", "price", "value", "consideration"])
        advance_amount = self._extract_amount(doc_lower, ["advance", "token", "down payment"])
        
        return f"""
**SALE DEED - SIMPLIFIED EXPLANATION**

**🏠 Property Transaction Details:**
[Sale Value: {property_value or 'Check document'}]
[Advance Paid: {advance_amount or 'Check document'}]

**📋 What This Document Means:**
This is a legal document that transfers property ownership from seller to buyer.

**💰 Financial Breakdown:**
- Total Property Value: {property_value or 'Check document'}
- Advance/Token Amount: {advance_amount or 'Check document'}
- Balance Payment: Usually within specified time

**👥 Parties Involved:**
- **Seller:** Current property owner
- **Buyer:** New property owner
- **Witnesses:** Legal requirement for validity

**📜 Key Legal Points:**
- Property ownership transfers after registration
- Seller must have clear title
- All dues must be cleared before sale
- Registration with sub-registrar mandatory

**⚠️ Important Checks:**
- Verify property documents (title deed, previous agreements)
- Check for existing loans or mortgages
- Ensure no legal disputes on property
- Verify property tax payments

**🚨 Red Flags to Watch:**
- Unclear property boundaries
- Missing property documents
- Outstanding property taxes
- Disputes with co-owners

**💡 Simple Advice:**
This is a legally binding document. Get legal review before signing. Ensure all property documents are verified and payments are made through proper channels.
        """
    
    def _simplify_employment_contract(self, document: str) -> str:
        """Simplify employment contract specifically"""
        doc_lower = document.lower()
        
        salary = self._extract_amount(doc_lower, ["salary", "pay", "compensation"])
        notice_period = self._extract_period(doc_lower, ["notice", "termination"])
        
        return f"""
**EMPLOYMENT CONTRACT - SIMPLIFIED EXPLANATION**

**💼 Job Terms:**
[Salary: {salary or 'Check document'}]
[Notice Period: {notice_period or 'Check document'}]

**📋 What This Contract Means:**
This document defines your employment relationship with the company.

**💰 Financial Terms:**
- Monthly/Annual Salary: {salary or 'Check document'}
- Payment Date: Usually month-end
- Bonus/Incentives: Check specific clauses
- Deductions: PF, ESI, TDS as per law

**⏰ Working Conditions:**
- Working Hours: Usually 8-9 hours/day
- Leave Policy: Check leave entitlements
- Probation Period: Initial assessment period
- Notice Period: {notice_period or 'Check document'}

**👤 Your Rights:**
- Timely salary payment
- Statutory benefits (PF, ESI)
- Safe working environment
- Leave as per policy
- Professional treatment

**🏢 Your Responsibilities:**
- Perform duties diligently
- Maintain confidentiality
- Follow company policies
- Protect company property
- Give proper notice before leaving

**⚠️ Important Clauses:**
- Non-compete restrictions
- Confidentiality obligations
- Termination conditions
- Dispute resolution

**🚨 Watch Out For:**
- Unreasonable notice periods
- Very restrictive non-compete clauses
- Unclear salary structure
- No proper termination terms

**💡 Simple Advice:**
Read all terms carefully. Understand your rights and obligations. Keep a copy of the contract. Seek legal advice for complex terms.
        """
    
    def _simplify_mou(self, document: str) -> str:
        """Simplify MOU specifically"""
        return """
**MEMORANDUM OF UNDERSTANDING (MOU) - SIMPLIFIED**

**📝 What This Document Is:**
An MOU is a formal agreement between parties showing their intention to work together.

**🤝 Key Points:**
- **Not Legally Binding** (usually)
- **Shows Intent** to collaborate
- **Outlines Understanding** between parties
- **Foundation** for future agreements

**📋 Common Contents:**
- Parties involved
- Purpose of collaboration
- Responsibilities of each party
- Timeline and milestones
- Financial arrangements (if any)
- Confidentiality terms

**⚠️ Important Notes:**
- MOU may not be enforceable in court
- Can be converted into legally binding contract
- Shows serious intent between parties
- Helps prevent misunderstandings

**💡 Simple Advice:**
MOU is good for showing intent but for legal protection, consider converting to a formal contract if significant commitments are involved.
        """
    
    def _simplify_affidavit(self, document: str) -> str:
        """Simplify affidavit specifically"""
        return f"""
**AFFIDAVIT - SIMPLIFIED EXPLANATION**

**📋 What This Document Means:**
This is a sworn written statement confirmed by oath or affirmation, used as evidence in legal proceedings.

**👤 Declarant:**
- Person making the sworn statement
- Must be of sound mind and legal age
- Personal knowledge of facts stated

**⚖️ Legal Purpose:**
- Evidence in court proceedings
- Supporting documentation for claims
- Legal verification of facts

**⚠️ Important Points:**
- False statements = perjury charges
- Must be signed before authorized official
- Facts must be within personal knowledge
- Can be used as evidence

**💡 Simple Advice:**
Only state facts you know are true. Sign in presence of authorized person. Keep copy for records.
        """
    
    def _simplify_power_of_attorney(self, document: str) -> str:
        """Simplify power of attorney specifically"""
        return f"""
**POWER OF ATTORNEY - SIMPLIFIED EXPLANATION**

**📋 What This Document Means:**
This document gives someone legal authority to act on your behalf for specific matters.

**👥 Parties Involved:**
- **Principal:** Person giving authority (you)
- **Agent/Attorney:** Person receiving authority
- Must be trusted individual

**⚖️ Legal Powers:**
- Financial transactions
- Property management
- Legal representation
- Business decisions

**📅 Duration:**
- Can be limited by time
- Can be limited by scope
- Can be revoked by principal

**⚠️ Important Points:**
- Agent must act in principal's best interest
- Cannot exceed given authority
- Must keep proper records
- Can be held liable for misuse

**💡 Simple Advice:**
Choose agent carefully. Specify exact powers and duration. Keep copies of all transactions.
        """
    
    def _simplify_partnership_agreement(self, document: str) -> str:
        """Simplify partnership agreement specifically"""
        return f"""
**PARTNERSHIP AGREEMENT - SIMPLIFIED EXPLANATION**

**📋 What This Document Means:**
This document establishes business relationship between two or more parties who share profits and losses.

**👥 Partners Involved:**
- All partners share ownership
- Equal rights in management (unless specified)
- Joint liability for debts

**💰 Financial Terms:**
- Profit sharing ratio
- Capital contribution requirements
- Loss sharing arrangement

**📅 Duration & Termination:**
- Can be perpetual or fixed term
- Partnership dissolves on death/withdrawal
- Notice periods for exit

**⚠️ Important Points:**
- All partners personally liable
- Business debts affect personal assets
- Written agreement essential
- Registration recommended

**💡 Simple Advice:**
Clear profit/loss sharing in writing. Define roles clearly. Consider limited liability partnership.
        """
    
    def _simplify_loan_agreement(self, document: str) -> str:
        """Simplify loan agreement specifically"""
        return f"""
**LOAN AGREEMENT - SIMPLIFIED EXPLANATION**

**📋 What This Document Means:**
This document sets terms for borrowing money and repayment conditions.

**👥 Parties Involved:**
- **Lender:** Person/institution providing money
- **Borrower:** Person receiving money
- Both have legal obligations

**💰 Financial Terms:**
- Principal amount borrowed
- Interest rate and calculation
- Repayment schedule
- Late payment penalties
- Security/collateral details

**📅 Key Dates:**
- Disbursement date
- First payment due
- Final payment date
- Grace periods

**⚠️ Important Points:**
- Interest rates must be reasonable
- Hidden charges illegal
- Default consequences serious
- Credit score impact

**💡 Simple Advice:**
Borrow only what you can repay. Read all terms carefully. Understand default consequences. Keep payment records.
        """
    
    def _simplify_will(self, document: str) -> str:
        """Simplify will specifically"""
        return f"""
**LAST WILL AND TESTAMENT - SIMPLIFIED EXPLANATION**

**📋 What This Document Means:**
This document states how your property and assets should be distributed after your death.

**👤 Testator:**
- Person making the will
- Must be of sound mind
- Can change will anytime while alive

**🏠 Beneficiaries:**
- People who receive assets
- Can be family, friends, organizations
- Must be clearly identified

**📅 Key Provisions:**
- Asset distribution
- Guardian appointment for minors
- Executor appointment
- Debt payment instructions

**⚠️ Important Points:**
- Must be signed by witnesses
- Should be updated after major life events
- Court probate usually required
- Can be contested by family

**💡 Simple Advice:**
Be specific about asset distribution. Choose reliable executor. Discuss with family. Store safely with lawyer.
        """
    
    def _simplify_court_document(self, document: str) -> str:
        """Simplify court documents specifically"""
        return f"""
**COURT DOCUMENT - SIMPLIFIED EXPLANATION**

**📋 What This Document Means:**
This is an official court document containing legal orders, judgments, or proceedings.

**⚖️ Legal Authority:**
- Issued by judge or court
- Legally binding on parties
- Enforceable by law

**👥 Parties Involved:**
- Plaintiff: Person filing case
- Defendant: Person responding to case
- May have multiple parties

**📅 Key Information:**
- Case number and court
- Hearing dates and orders
- Judgment amounts or decisions
- Compliance requirements

**⚠️ Important Points:**
- Must be followed exactly
- Non-compliance has penalties
- Appeal rights and deadlines
- Legal precedent impact

**💡 Simple Advice:**
Read orders carefully. Meet all deadlines. Seek legal advice for complex orders. Keep all court documents.
        """
    
    def _simplify_general_contract(self, document: str) -> str:
        """Simplify general contract specifically"""
        return f"""
**CONTRACT - SIMPLIFIED EXPLANATION**

**📋 What This Document Means:**
This is a legally binding agreement between parties creating specific rights and obligations.

**👥 Parties Involved:**
- All parties have equal standing
- Each has rights and responsibilities
- Mutual consent required

**📅 Essential Elements:**
- Clear terms and conditions
- Specific performance requirements
- Payment and delivery details
- Duration and termination

**⚠️ Important Points:**
- Must be signed by all parties
- Changes require mutual agreement
- Breach has legal consequences
- Force majeure clauses

**💡 Simple Advice:**
Read all terms before signing. Understand your obligations. Keep copy. Seek legal advice for unclear terms.
        """
    
    def _simplify_general_document(self, document: str) -> str:
        """Simplify general legal document"""
        # Extract key information using patterns
        parties = self._extract_parties(document)
        dates = self._extract_dates(document)
        amounts = self._extract_all_amounts(document)
        
        return f"""
**LEGAL DOCUMENT - SIMPLIFIED EXPLANATION**

**👥 Parties Involved:**
{parties or 'Identify from document'}

**📅 Important Dates:**
{dates or 'Check document for dates'}

**💰 Financial Information:**
{amounts or 'Check document for amounts'}

**📋 Document Purpose:**
This appears to be a legal agreement that creates rights and obligations between the parties.

**🔍 Key Elements to Check:**
1. **Parties:** Who is bound by this document
2. **Terms:** What each party must do
3. **Duration:** How long the agreement lasts
4. **Penalties:** What happens if someone breaks the rules
5. **Termination:** How to end the agreement

**⚠️ Important Points:**
- Read all clauses carefully
- Understand your obligations
- Check for hidden fees or penalties
- Verify all details are correct
- Keep a copy for your records

**💡 Simple Advice:**
Legal documents create binding obligations. Make sure you understand every term before signing. Consider getting legal advice for important documents.
        """
    
    def _extract_parties(self, text: str) -> str:
        """Extract party names from document"""
        lines = text.split('\n')
        parties = []
        
        for line in lines:
            # Look for common party indicators
            if any(indicator in line.lower() for indicator in ['party', 'between', 'and', 'mr.', 'mrs.', 'ms.', 'dr.']):
                if len(line.strip()) > 5 and len(line.strip()) < 100:
                    parties.append(line.strip())
        
        return '\n'.join(parties[:3]) if parties else None
    
    def _extract_dates(self, text: str) -> str:
        """Extract dates from document"""
        import re
        date_pattern = r'\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{2,4}[-/]\d{1,2}[-/]\d{1,2}'
        dates = re.findall(date_pattern, text)
        return ', '.join(dates[:5]) if dates else None
    
    def _extract_all_amounts(self, text: str) -> str:
        """Extract all monetary amounts from document"""
        amounts = []
        import re
        
        # Look for various amount patterns
        patterns = [
            r'₹\s*[\d,]+(?:\.\d{2})?',
            r'Rs\.\s*[\d,]+(?:\.\d{2})?',
            r'[\d,]+(?:\.\d{2})?\s*(?:rupees|Rs|INR)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            amounts.extend(matches)
        
        return ', '.join(amounts[:5]) if amounts else None
    
    def _simplify_rent_agreement(self, document: str) -> str:
        """Simplify rent agreement specifically"""
        doc_lower = document.lower()
        
        # Extract key information using regex patterns
        rent_amount = self._extract_amount(doc_lower, ["rent", "monthly rent", "rental"])
        security_deposit = self._extract_amount(doc_lower, ["security deposit", "deposit"])
        lock_in_period = self._extract_period(doc_lower, ["lock-in", "lock in"])
        notice_period = self._extract_period(doc_lower, ["notice", "termination"])
        
        return f"""
**RENT AGREEMENT - SIMPLIFIED EXPLANATION**

**🏠 Property Details:**
[Rent amount: {rent_amount or 'Not specified'} per month]
[Security deposit: {security_deposit or 'Not specified'}]

**⏰ Duration & Terms:**
[Lock-in period: {lock_in_period or 'Not specified'}]
[Notice period: {notice_period or 'Not specified'}]

**💰 Financial Summary:**
- Monthly Rent: {rent_amount or 'Check document'}
- Security Deposit: {security_deposit or 'Check document'}
- Payment due date: Usually 1st of month

**🔑 Rights & Responsibilities:**

**Tenant Responsibilities:**
- Pay rent on time
- Maintain property properly
- Not sublet without permission
- Return property in good condition

**Landlord Responsibilities:**
- Provide peaceful possession
- Maintain structure and fixtures
- Return security deposit after tenure

**⚠️ Important Points to Remember:**
- Always get written receipts for rent payments
- Take photos of property condition at start
- Keep copy of agreement safe
- Follow proper notice period for termination

**🚨 Risks to Watch For:**
- Unreasonable penalty clauses
- Very long lock-in periods
- Unclear maintenance responsibilities
- No proper termination clause

**Simple Advice:**
This agreement creates legal rights and duties. Make sure you understand all terms before signing. Keep records of all payments and communications.
        """
    
    def _extract_amount(self, text: str, keywords: List[str]) -> str:
        """Extract monetary amount from text"""
        for keyword in keywords:
            pattern = rf'{keyword}[^\d]*(\d+(?:,\d+)*(?:\.\d+)?)\s*(?:rs|rupees|inr|₹)?'
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                amount = match.group(1)
                return f"₹{amount}"
        return None
    
    def _extract_period(self, text: str, keywords: List[str]) -> str:
        """Extract time period from text"""
        for keyword in keywords:
            pattern = rf'{keyword}[^\d]*(\d+)\s*(?:months?|days?)'
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                period = match.group(1)
                unit = "months" if "month" in match.group(0) else "days"
                return f"{period} {unit}"
        return None
    
    def _get_demo_judgment(self) -> str:
        """Get demo judgment text"""
        return """
SUPREME COURT OF INDIA
Civil Appeal No. 1234 of 2023

Facts: The appellant purchased a property from the respondent in 2020. 
The respondent failed to provide proper title documents as agreed.

Issue: Whether the appellant is entitled to specific performance of contract.

Reasoning: The court held that the respondent was bound by the contract 
terms and failure to provide clear title constituted breach.

Decision: Appeal allowed. Respondent directed to execute sale deed within 30 days.
        """
    
    def _get_demo_document(self) -> str:
        """Get demo rent agreement"""
        return """
RENT AGREEMENT

This Rent Agreement made on 1st January 2024 between:
Owner: Mr. ABC (Landlord)
Tenant: Mr. XYZ (Tenant)

Property: Flat No. 101, ABC Building, Mumbai

Rent: Rs. 25,000 per month
Security Deposit: Rs. 75,000
Duration: 11 months
Lock-in: 6 months

Maintenance: Tenant responsible for internal maintenance
Notice Period: 1 month for termination
        """
    
    def display_response(self, response: LegalResponse) -> None:
        """Display formatted response"""
        print(f"\n{'='*60}")
        print(f"MODE: {response.mode}")
        if response.ai_enhanced:
            print("🤖 AI-Enhanced Response (GPT-4 Mini)")
        print('='*60)
        print(response.content)
        
        if response.sections:
            print(f"\n**Relevant Sections:** {', '.join(response.sections)}")
        
        if response.remedies:
            print(f"\n**Available Remedies:** {', '.join(response.remedies)}")
        
        print("\n" + "="*60)
    
    def run(self) -> None:
        """Main application loop"""
        print("Welcome to Indian Legal AI Assistant!")
        print("Focused on Indian Law - Citizen Friendly Legal Help")
        
        if self.use_ai:
            print("🤖 AI-Enhanced Mode Active with GPT-4 Mini")
        else:
            print("⚙️ Basic Mode (Set OPENAI_API_KEY for AI enhancement)")
        
        while True:
            try:
                self.display_menu()
                choice = self.get_user_input("Enter your choice (0-4):")
                
                if choice == "0":
                    print("\nThank you for using Indian Legal AI Assistant!")
                    break
                
                elif choice == Mode.LEGAL_ADVICE.value:
                    response = self.legal_advice_mode()
                    self.display_response(response)
                
                elif choice == Mode.IPC_PREDICTOR.value:
                    response = self.ipc_predictor_mode()
                    self.display_response(response)
                
                elif choice == Mode.JUDGMENT_SUMMARIZER.value:
                    response = self.judgment_summarizer_mode()
                    self.display_response(response)
                
                elif choice == Mode.DOCUMENT_SIMPLIFIER.value:
                    response = self.document_simplifier_mode()
                    self.display_response(response)
                
                else:
                    print("Invalid choice! Please select 0-4.")
                
                input("\nPress Enter to continue...")
                
            except KeyboardInterrupt:
                print("\n\nExiting... Thank you!")
                break
            except Exception as e:
                print(f"\nError: {e}")
                input("Press Enter to continue...")

if __name__ == "__main__":
    # Get OpenAI API key from environment or prompt user
    openai_api_key = os.getenv('OPENAI_API_KEY')
    if not openai_api_key and OPENAI_AVAILABLE:
        print("OpenAI is available but no API key found.")
        print("You can:")
        print("1. Set OPENAI_API_KEY environment variable")
        print("2. Enter API key now")
        print("3. Continue without AI (basic mode)")
        
        choice = input("Choose option (1/2/3): ").strip()
        if choice == "2":
            openai_api_key = input("Enter your OpenAI API key: ").strip()
        elif choice == "3":
            openai_api_key = None
    
    assistant = IndianLegalAIAssistant(openai_api_key=openai_api_key)
    assistant.run()
