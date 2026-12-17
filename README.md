# Kavach
KAVACH is a multilingual digital safety and plain-language assistant powered exclusively by BharatGen Param 2 Embedding, designed to detect potential fraud, identify manipulation indicators, and simplify complex communication through context-aware semantic analysis.
# KAVACH — Multilingual Digital Safety Assistant

## Overview

KAVACH is a digital safety and language accessibility tool developed for the BharatGen Embeddathon using Param 2 Embedding as its sole runtime AI model.

It aims to help people in India recognise potentially fraudulent messages and understand complex communication across language barriers.

## Problem Statement

Digital fraud and complicated technical terminology create significant challenges for users, particularly elderly citizens, first-time digital banking users and people who face language barriers.

KAVACH addresses these challenges through multilingual semantic analysis rather than relying exclusively on keyword matching.

## Key Features

### 1. Multilingual Fraud Detection

- Semantic analysis of suspicious messages.
- Identification of potential threats, urgency, impersonation and manipulation.
- Multiple warning levels, including uncertain results.
- Analysis independent of the selected interface language.

### 2. Language Simplification

- Context-aware word and phrase substitution.
- Dictionary-assisted semantic retrieval.
- Same-language and second-language explanations.
- Verification of reconstructed sentences using Param 2.
- Preservation of original wording when semantic confidence is insufficient.

### 3. Accessible Interface

- 23 selectable interface languages.
- Light and dark modes.
- Separate fraud detection and simplification tools.
- Regional background illustrations.
- One-time API credential configuration.

## Technology Stack

- BharatGen Param 2 Embedding
- Python
- Streamlit
- NumPy
- SQLite
- Requests
- Keyring
- Optional NLTK WordNet

## How to Run

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Configure your BharatGen API key privately and launch the application:

```bash
cd src
python setup_key.py --ensure
python -m streamlit run app.py
```

Windows users can alternatively run START_WINDOWS.bat.

## Model Usage

Param 2 Embedding is the only AI model used at runtime.

Model calls include:

- Embedding input messages.
- Indexing semantic risk and dictionary references.
- Ranking possible lexical substitutions.
- Comparing original and reconstructed sentences.
- Retrieving semantically related explanations.

All classification, caching, dictionary retrieval and output construction are performed through deterministic programming.

## Evaluation

The project has undergone offline software testing and live Param 2 evaluation.

| Evaluation metric | Result |
|---|---:|
| Offline software tests | 72/72 |
| Expected simplification concepts retrieved | 15/15 |
| Successful sentence reconstructions | 6/9 |
| Individual lexical substitutions | 15 |
| Number and URL preservation checks | 18/18 |
| Multilingual glossary routing checks | 46/46 |

These results are based on synthetic evaluation cases and are not representative of real-world accuracy.

Detailed results, historical fraud detection results and evaluation limitations are available in EVALUATION.md and the evaluation directory.

## Language Coverage

The interface supports 22 Indian languages and English.

Live semantic evaluation has been conducted in English, Hindi, Marathi and Tamil, with additional glossary output and offline language-routing checks.

Extended dictionary coverage currently focuses on English, Hindi, Marathi and Tamil.

## Limitations

- Semantic similarity does not guarantee identical meaning.
- Fraud assessments are warnings, not confirmation of fraud or safety.
- Cross-language explanations are retrieved rather than generated translations.
- External dictionary coverage varies by language.
- Native-speaker validation and broader real-world evaluation are required.

## Future Vision

- Expand multilingual dictionary coverage.
- Improve contextual fraud detection.
- Introduce progressive lexical substitution.
- Support more complex communication.
- Develop a mobile-accessible version.

## Privacy and Security

API credentials are stored outside the repository.

Users should never submit sensitive personal details, passwords, OTPs or actual confidential messages.

## Credits

- BharatGen — Param 2 Embedding
- Python
- Streamlit
- NumPy
- Requests
- Keyring
- Princeton WordNet
- NLTK
- Free Dictionary API

Development, synthetic testing data, localization drafts and interface illustrations were created with ChatGPT assistance. No additional AI model is used at product runtime.

## Declaration

KAVACH was developed for the BharatGen Embeddathon and uses BharatGen Param 2 Embedding as its sole runtime AI model.
