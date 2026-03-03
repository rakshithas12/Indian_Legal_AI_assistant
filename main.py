#!/usr/bin/env python3
"""
Indian Legal AI Assistant - Hackathon Demo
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
            remedies=response.get("remedies", [])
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
        
        # Analyze facts and match with IPC sections
        for crime, data in self.ipc_sections.items():
            if crime in facts_lower:
                predicted_sections.extend(data["sections"])
                analysis.append(f"**Section {data['sections'][0]} - {data['description']}")
                analysis.append(f"   - Bailable: {'Yes' if data['bailable'] else 'No'}")
                analysis.append(f"   - Punishment: {data['punishment']}")
        
        if not predicted_sections:
            return {
                "content": """
**IPC SECTION ANALYSIS**

Based on the facts provided, I need more specific information to accurately predict IPC sections.

**Please provide details about:**
- What exactly happened
- Any property involved
- Whether force/violence was used
- Financial loss (if any)
- Weapons used (if any)

**Common IPC Sections to Consider:**
- Section 379: Theft (property stolen without force)
- Section 420: Cheating (deception for financial gain)
- Section 351: Assault (threat or use of force)
- Section 506: Criminal intimidation

**For accurate prediction, please provide:**
1. Complete sequence of events
2. Property/value involved
3. Any injuries sustained
4. Relationship between parties
                """,
                "sections": []
            }
        
        content = "**IPC SECTION PREDICTION**\n\n" + "\n".join(analysis)
        content += f"\n\n**Total Sections Identified: {len(set(predicted_sections))}"
        content += f"\n**Sections: {', '.join(set(predicted_sections))}"
        
        return {
            "content": content,
            "sections": list(set(predicted_sections))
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
        
        # Simple keyword-based summarization
        summary = """
**JUDGMENT SUMMARY**

**Facts of the Case:**
[Based on provided text - key events and circumstances]

**Legal Issue:**
[Main legal question before the court]

**Court's Reasoning:**
[Legal principles applied and analysis]

**Final Decision:**
[Judgment and orders passed]

**Important Legal Principle:**
[Key legal precedent established]
        """
        
        return summary
    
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
        if len(document) < 100:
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
        
        # Enhanced document analysis for rent agreements
        doc_lower = document.lower()
        
        # Check if it's a rent agreement
        if any(term in doc_lower for term in ["rent agreement", "lease agreement", "tenant", "landlord", "rental"]):
            return self._simplify_rent_agreement(document)
        
        # General document simplification
        simplified = """
**LEGAL DOCUMENT - SIMPLIFIED EXPLANATION**

**1. Parties Involved:**
[Identified from document]

**2. Purpose of Agreement:**
[Main objective of the document]

**3. Financial Terms:**
[Payment details, penalties, security deposits]

**4. Duration:**
[Start date, end date, lock-in period]

**5. Rights & Responsibilities:**
[What each party must do]

**6. Penalty/Breach Clause:**
[Consequences of breaking agreement]

**7. Important Risks:**
[Points to be careful about]

**Simple Language Summary:**
[Plain English explanation]
        """
        
        return simplified
    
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
    import os
    openai_api_key = os.getenv('OPENAI_API_KEY')
    assistant = IndianLegalAIAssistant(openai_api_key=openai_api_key)
    assistant.run()
