# KAVACH
**Multilingual scam-risk screening and plain-language aid for India**

Kavach helps people interpret unfamiliar digital messages, identify potentially manipulative communication and understand difficult security or banking terminology. A single dashboard has two separate tools: message screening and dictionary-assisted simplification. Choose among 23 display languages and a light/dark appearance. The model input language need not match the display language.

## Run on Windows

1. Extract the project folder. Open the folder containing START_WINDOWS.bat and the src folder.
2. Double-click START_WINDOWS.bat. It installs requirements and, if needed, asks for the issued BharatGen key once in a hidden terminal prompt. The existing PARAM_API_KEY environment variable takes precedence. A saved key is held in your operating system credential store via keyring, not the repository. To replace the saved key later, double-click SETUP_API_KEY.bat. If the credential backend is unavailable, set PARAM_API_KEY as a private Windows user environment variable and open a new terminal. Never include keys in the repo.
3. Open the local Streamlit URL shown in the terminal (typically http://localhost:8501). Keep the terminal open.
4. Choose a language and either tool. Enter only invented or carefully redacted sample messages and confirm consent before analysis. Press Ctrl+C in the terminal to stop.
5. Optional local English WordNet: double-click INSTALL_WORDNET_WINDOWS.bat. Base application runs without WordNet.

Manual launch:
```bat
python -m pip install -r requirements.txt
cd src
python setup_key.py --ensure
python -m streamlit run app.py
```

## What it does
- **Screen messages:** Param 2 compares a message's meaning with 33 cached risk, protective, ordinary and ambiguous anchors; deterministic scores combine independent indicators. Longer inputs are analysed in overlapping windows. High/elevated/uncertain/lower concern are warnings, not calibrated probabilities or sender verification.
- **Read simpler language:** an editable 40-concept lexical library and optional local English WordNet provide alternatives. Param 2 ranks contextual alternatives and verifies reconstructed text. Strict thresholds may preserve the original. The optional online English dictionary accepts an explicitly chosen word only. Cross-language mode retrieves available explanations, not full translation.
- **UI:** regional illustrations, localized display language, localized theme controls and two clean tool views. Technical tests remain separate CLI commands.

The richer curated dictionary currently covers English, Hindi, Marathi and Tamil. All 23 language choices have basic draft glossary and UI strings, not validated full-language accuracy. WordNet and online dictionary lookup are English-focused. Static localized labels include some Romanized/code-mixed drafts; native-speaker review is needed. Six regional artworks are shared across languages and are AI-generated illustrations, not real photographs.

## Model and security
Runtime AI inference uses only BharatGen Param 2 Embedding (model identifier param2-embedding; event-issued API). NumPy cosine similarity, thresholding, lookup, lexical substitution, caching and localization are deterministic programming. WordNet is a lexical database; the optional online dictionary supplies data, not an extra AI inference model. No generative or translation model is called by the app.

The key is stored outside the project. User messages are sent to BharatGen after consent; limited normalization does not remove all personal information. Never paste actual private messages, credentials or personal identifiers. Only explicitly entered English words are sent to the optional online dictionary, not the whole message or key. No links are followed. No results guarantee safety, truth, grammar or equivalent meaning. Independently verify requests.

## Complete model-call inventory (Param 2 only)
- Screening: 33 synthetic anchors once per cache; one embedding per short input, contextual windows plus full input when applicable for longer messages.
- Reading aid: original query, up to three candidate context embeddings per analysed entry, final combined rewrite check when applicable, optional public concept index (up to 40 anchors), optional local WordNet or online English dictionary sense and synonym ranking. Only public anchors cached on disk.
- Evaluation scripts: same current engines, historical baseline reference/prototype engines (156, 11 or 24 anchors depending script), optional harmless 2-input batch capability test, and semantic glossary evaluation (eight anchors and one query per case). Every embedding uses the same Param 2 endpoint and model. Exact glossary and offline tests require no API.
- External optional dictionary request is a non-AI lexical lookup; hardware/OS credential storage and generated images are not runtime model calls.

## Evaluate
```bat
cd src
python -m unittest discover -s tests -v
python run_v8_challenges.py
python run_v9_lexical_challenges.py
```
Double-click TEST_FRAUD_WINDOWS.bat for the current fraud evaluation; on successful completion it copies the live JSON and generates a short metrics summary in evaluation/. See **EVALUATION.md** for live measurements, actual examples, pending final-engine fraud evaluation and limitations. The final current engine is V8 for screening and V9 for simplification; V7 fraud measurements are historical only. See extra/TECHNICAL_NOTES.md for the architecture evolution and detailed thresholds (historical UI descriptions may differ).

## Credits
Original code, synthetic evaluation examples, initial lexicon and localization drafts developed with ChatGPT coding assistance. No other runtime AI model. No external corpus is bundled.
- [BharatGen](https://bharatgen.com/events/embeddathon/) — Param 2 Embedding.
- [Python](https://www.python.org/), [Requests](https://github.com/psf/requests), [Streamlit](https://github.com/streamlit/streamlit), [NumPy](https://numpy.org/), [keyring](https://github.com/jaraco/keyring) — open-source runtime libraries.
- Optional [NLTK](https://www.nltk.org/) lexical corpus interface and [Princeton WordNet](https://wordnet.princeton.edu/) — retain downloaded corpus license.
- Optional [Free Dictionary API](https://github.com/meetDeveloper/freeDictionaryAPI) — sources/licenses displayed if supplied by service; no online corpus redistributed.
- Regional visual assets produced with ChatGPT ImageGen during development; see src/assets/CREDITS.md for provenance and prompt. No image generation at runtime.
