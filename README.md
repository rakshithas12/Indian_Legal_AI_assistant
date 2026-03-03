# Indian Legal AI Assistant - Hackathon Demo

A comprehensive legal assistant designed specifically for Indian law, helping citizens, students, and professionals understand legal matters in a simple, accurate, and structured way.

## Features

### 🚀 4 Operational Modes

1. **Legal Advice Mode** - Get practical guidance on various legal issues
2. **IPC Section Predictor Mode** - Analyze crime facts to identify relevant IPC sections
3. **Judgment Summarizer Mode** - Break down complex court judgments into simple summaries
4. **Legal Document Simplifier Mode** - Convert complex legal documents into plain English

### 🎯 Key Capabilities

- **Citizen-Friendly Language**: Avoids legal jargon unless explaining it
- **Structured Responses**: Uses headings and bullet points for clarity
- **Indian Law Focus**: Specifically designed for Indian legal framework
- **Practical Guidance**: Provides actionable steps and remedies
- **Demo Examples**: Built-in examples for quick testing

## Installation

### Prerequisites
- Python 3.7 or higher
- No external dependencies required (uses Python standard library)

### Setup

1. Clone or download the project
2. Navigate to the project directory
3. Run the application:

```bash
python main.py
```

## Usage Guide

### Mode 1: Legal Advice Mode
- **Purpose**: Get practical legal guidance
- **Input**: Describe your legal issue in simple terms
- **Output**: Relevant laws, remedies, and procedural steps
- **Example Issues**: Rental disputes, marriage problems, consumer complaints

### Mode 2: IPC Section Predictor Mode
- **Purpose**: Identify relevant IPC sections from crime facts
- **Input**: Describe what happened in the incident
- **Output**: Applicable IPC sections with explanations
- **Features**: Indicates bailable/non-bailable status and punishments

### Mode 3: Judgment Summarizer Mode
- **Purpose**: Simplify complex court judgments
- **Input**: Paste court judgment text
- **Output**: Structured summary with facts, issues, reasoning, and decision
- **Demo**: Type 'demo' to see example judgment summarization

### Mode 4: Legal Document Simplifier Mode
- **Purpose**: Convert legal documents to plain English
- **Input**: Paste legal document (Rent Agreement, Contract, MOU, etc.)
- **Output**: Simple explanation of terms, rights, responsibilities, and risks
- **Demo**: Type 'demo' to see example document simplification

## Sample Interactions

### Legal Advice Example
```
Input: "My landlord is not returning my security deposit"
Output: Guidance on Rent Control Act, legal remedies, procedural steps
```

### IPC Prediction Example
```
Input: "Someone stole my wallet from my pocket"
Output: Section 379 - Theft (Bailable, up to 3 years imprisonment)
```

### Document Simplification Example
```
Input: Rent Agreement text
Output: Simple breakdown of rent amount, deposit, lock-in period, termination rules
```

## Technical Architecture

### Core Components
- **Mode Selection System**: Enum-based mode management
- **Legal Knowledge Base**: Built-in IPC sections and legal acts
- **Response Structuring**: Dataclass-based response formatting
- **User Interface**: Simple command-line interface

### Data Sources
- IPC sections with bailable status and punishments
- Major Indian legal acts (Hindu Marriage Act, Consumer Protection Act, etc.)
- Common legal scenarios and remedies

## Project Structure

```
indian_legal_ai_assistant/
├── main.py              # Main application with all modes
├── requirements.txt     # Dependencies (minimal)
└── README.md           # This file
```

## Key Features Explained

### Legal Advice Mode
- Identifies relevant Indian Acts and Sections
- Explains available remedies
- Provides procedural steps (FIR, civil suit, complaint)
- Keeps explanations practical and structured

### IPC Section Predictor Mode
- Analyzes facts to identify relevant IPC sections
- Explains WHY each section applies
- Mentions bailable/non-bailable status
- Avoids irrelevant sections

### Judgment Summarizer Mode
- Summarizes into: Facts, Legal Issue, Court's Reasoning, Final Decision
- Extracts important legal principles
- Makes complex judgments easy to understand

### Legal Document Simplifier Mode
- Explains documents in simple language
- Breaks into: Parties, Purpose, Financial Terms, Duration, Rights & Responsibilities
- Highlights unfair or risky clauses
- Special handling for rent agreements

## Multilingual Support

The system is designed to support multiple Indian languages. When users ask for responses in Hindi, Kannada, Tamil, Telugu, or other Indian languages, the assistant can translate the explanations while maintaining legal meaning.

## Voice Mode Support

For voice output applications, the system provides:
- Short, clear sentences
- Natural speech patterns
- Avoided complex formatting

## Important Notes

- **Indian Law Focus**: System is designed specifically for Indian legal framework
- **Educational Purpose**: For hackathon demonstration and legal awareness
- **Not Legal Advice**: For complex matters, always consult qualified legal professionals
- **Accuracy**: Built on standard legal knowledge, but laws may vary by state

## Future Enhancements

- Web interface using Flask/Streamlit
- Database integration for larger legal knowledge base
- ML-based text analysis for better accuracy
- State-specific law integration
- Real-time legal updates

## Contributing

This is a hackathon project designed for demonstration purposes. The codebase is structured to be easily extensible for additional features and improvements.

## License

Educational and demonstration purposes only.

---

**Indian Legal AI Assistant** - Making Indian Law Accessible to Everyone! 🇮🇳
