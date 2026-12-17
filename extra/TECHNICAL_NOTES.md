# Kavach V9 — multilingual scam-message screening and dictionary-assisted reading aid

Kavach helps users notice potentially manipulative messages and understand difficult digital-security terminology. Designed for BharatGen's Embeddathon, it uses **Param 2 Embedding as the sole runtime AI model**. It cannot establish fraud, sender identity or the safety of a transaction.

## Start on Windows

1. Extract the ZIP. In File Explorer, open the Kavach_v9 folder containing app.py.
2. Double-click START_WINDOWS.bat, or open a terminal in that folder and execute:
   ```bat
   python -m pip install -r requirements.txt
   python -m streamlit run app.py
   ```
3. The local dashboard opens in the browser. If PARAM_API_KEY is already set, it is used automatically. Otherwise enter your issued key in the hidden sidebar field. Never publish the key.
4. Select a display language from the 23 buttons. Screening accepts text in any supported input language, independently of the UI. Use only invented or thoroughly redacted messages; tick the consent checkbox and analyse.
5. Select the reading-aid tab. Choose source language and same-language or second-language explanation. If you enable semantic retrieval, confirm consent and submit your synthetic text. The basic glossary works offline. Technical labels remain English; localized UI and warning strings are draft translations, some Romanized/code-mixed (including Kashmiri, Manipuri, Santali and Bodo), and need native-speaker review.

To stop Streamlit, go to the terminal running it and press Ctrl+C. The CLI alternative is `python main.py`.

## What changed from V7

The participant's reported V7 live evaluation on 16 synthetic tests had 9/12 known-label matches, three known-label abstentions, zero wrong definitive known-label results, and only 1/4 expected ambiguous cases abstained. Overall 10/16 matched. V6 had 0/12 known matches and 4/4 expected ambiguous abstentions on a different synthetic set. Neither is a statistically representative accuracy estimate.

V8 uses 11 opposing-intent scenario pairs (22 anchors), six independent ordinary-communication anchors and five ambiguous-intent anchors: 33 anchors total, shared across languages. No exact keyword list is used for screening. The decision logic uses paired cosine margins, counts distinct risk topics (not duplicate examples), checks for conflicting protective evidence, and abstains on insufficient or ambiguous evidence. All new thresholds are hand-selected development hypotheses, not calibrated fraud likelihoods. Positive ordinary evidence is required for LOWER CONCERN; it is never confirmation that a sender is legitimate. Actual V8 live scores are pending.

Short valid messages use one query embedding. Long messages (up to 4000 characters) are split into contextual overlapping windows; up to 1200 characters also have a full-message embedding. The final decision conservatively aggregates the windows. NumPy vectorised matrix comparisons avoid repeated Python dot-product loops. No external trained classifier or additional AI model is used. The initial anchors are cached on disk; do not delete the cache unless troubleshooting. You may copy your V7 .cache directory to V8 before starting: the old prototype fingerprint is verified and 22 unchanged embeddings reused, so only 11 new anchors need indexing. Optional batch mode probes harmless synthetic texts, then batches up to eight inputs when supported. Auth/access/rate-limit errors stop the request; single-string mode is the default. Batching reduces HTTP requests, not embedding count.

The optional original 156-reference comparison remains available for short messages (<=1200 characters), reusing the query vector. The older evaluation scripts are retained as historical baselines.

## Historical V8 reading aid (baseline)

The aid annotates exact terms (OTP, PIN, KYC, CVV, URL, phishing and available script aliases) while retaining the original text and negation. Optional Param 2 retrieval compares input meaning with eight cached English topic anchors including payment verification and credential-protection advice. It retrieves up to three related semantic topics in addition to any exact glossary matches, subject to its current score cutoffs. Stored local explanations are selected in the user's chosen language. It may abstain, retrieve unrelated concepts or miss a topic. It does NOT generate translations, rewrite arbitrary paragraphs, or claim to simplify every word. Second-language output is a set of related explanations, not a verbatim translation. Exact glossary lookup uses no model. Glossary and safety-message text are draft, not independently certified.

## Historical V8 evaluation (fraud runner still current)

Run the following commands in the folder with app.py (after installing requirements). The API key is read from PARAM_API_KEY or requested privately if absent.

```bat
python -m unittest discover -s tests -v
python run_v8_challenges.py
python run_simplification_challenges.py
```

- Offline unit suite: 53 tests passed during packaging; mocked/artificial embeddings test behavior, score logic, cache migration and text preservation. This is not live model accuracy.
- Fraud test: 27 newly authored synthetic challenges across English, Hindi, Marathi, Tamil, Bengali, Gujarati and Telugu. Includes varied intents, long input, educational context and ambiguous requests. Outputs v8_results.json, with known-label and ambiguity metrics separately. Labels are provisional author judgments; report actual outcomes, not target scores.
- Optional `python run_v8_challenges.py --development` revisits the previously inspected V7 16-message test set, saving a separate development report for a direct comparison. Do not count it as held-out.
- Reading-aid test: 46 local glossary checks (same- and second-language routes covering all 23 language choices); 16 new semantic cases across seven source languages including 12 positive paraphrases without intended exact glossary terms and four unrelated inputs. Measures top-topic match, exact expected topic set, unrelated topics, abstention and correct target catalog routing. Saves simplification_results.json with the returned explanations for manual review. Neither source labels nor catalog-routing checks measure real translation quality or readability. Ask native speakers to review preservation of meaning, clear wording, script suitability and whether the explanation is actually useful. `python run_simplification_challenges.py --offline` needs no API and saves a separate offline report. The packaging run passed 46/46.
- Append `--batch` to either live command if you want to probe array support. A failing API run does not count as completed evaluation.
- V8 live evaluation has not yet been run by the developer because the issued API key is not available here. Report your actual live results with limitations. Do not tune on these cases and then label them independent validation.

## Historical V8 model-call inventory (fraud still current)

- Endpoint: https://api-3cf4b59f.bharatgen.com/v1/embeddings; model: param2-embedding.
- V8 screen: initially 33 reference embeddings (11 new when migrated); one query embedding for a short valid text; multiple windows for longer text.
- Optional batch probe: two synthetic inputs. Optional baseline: 156 cached synthetic references, no extra query embedding.
- Reading aid: cached eight topic anchors plus a query embedding in semantic mode, or zero calls in local glossary mode.
- Historical evaluation scripts: 156-reference baseline, 11-anchor V6, 24-anchor V7. All use Param 2 only.
- Localization, vector math, caching, policy thresholds and retrieval are deterministic code. No other inference/translation service is called.

## Privacy and safety

Use only invented or carefully redacted texts in this prototype. Limited local replacement of links, email addresses and some numbers cannot detect all sensitive data. The hosted service receives the resulting text; do not enter credentials, personal details or actual private messages. No links opened. Only synthetic reference embeddings cached on disk; evaluation files contain synthetic test inputs. Always independently verify requests before acting; no score is a fraud probability. This is not production fraud prevention.

## Originality, external components and submission

Original application code and synthetic evaluation cases created with ChatGPT coding assistance. Static translations and glossary drafts also AI-assisted during development, not at product runtime. No external corpus is bundled. Open-source dependencies credited below. The product uses only the provided BharatGen embedding model at runtime.
- [Python](https://www.python.org/) — PSF license
- [Requests](https://github.com/psf/requests) — Apache 2.0
- [Streamlit](https://github.com/streamlit/streamlit) — Apache 2.0
- [NumPy](https://numpy.org/) — BSD 3-Clause
- [BharatGen event](https://bharatgen.com/events/embeddathon/)

For the requested submission, publish the source code, this README, and actual evaluation JSON or a concise summary in one repository link. A demo is optional. Never publish API keys or real private messages. Confirm the organisers' rules, including their policy on AI-assisted development; do not claim full-language accuracy or production readiness based on these small synthetic sets.
