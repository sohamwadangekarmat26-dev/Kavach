# Kavach — short evaluation

## Method
All test inputs are synthetic, author-created examples, not representative real-world fraud data. Param 2 was the sole inference model in the participant's live tests. V7 tested 16 fraud-screening messages in English, Hindi, Marathi and Tamil. V9 tested 18 lexical cases incl. four languages in the richer lexicon, cross-language retrieval, one paraphrase and unrelated texts. Same/second-language routing was tested separately for all 23 glossary choices. The final dashboard uses the V8 risk engine and V9 reading engine with presentation and credential-handling changes. Only earlier V7 fraud live evidence is available; the V8 fraud engine in the final dashboard still requires its own live run. Do not treat V7 scores as final-engine results.

## Measured outcomes

| Evaluation | Result | Interpretation |
|---|---|---|
| V7 fraud known-label expected matches | 9/12 (75%) | 3 uncertain, no wrong definitive known-label decisions on this small set |
| V7 fraud ambiguous cases correctly uncertain | 1/4 (25%) | Main weakness; 3 ambiguous cases returned lower concern |
| V9 simplification expected concepts retrieved | 15/15 (100%) | Includes a semantic paraphrase for OTP that offline lookup missed; one test returned an additional relevant concept |
| V9 simplification expected concepts offline | 14/15 (93.3%) | Exact dictionary matching baseline |
| V9 reconstruction among 9 designated cases | 6/9 (66.7%) | 15 substitutions; final verification rejected 3 combined rewrites |
| V9 unrelated synthetic messages | 3/3 no match | Small negative set, not a general abstention guarantee |
| V9 number/link preservation checks | 18/18 | Includes cases without rewriting; not a complete safety/meaning test |
| V9 glossary language routes | 46/46 | Verifies target catalog routing, not translation quality |
| Final offline software regression suite | 72/72 | Mocked/artificial embeddings; not live accuracy |

Evidence: evaluation/v7_fraud_live.json; evaluation/v9_simplification_live.json; evaluation/offline_test_log.txt. V7 and V9 evidence are participant-supplied live API outputs. No API credentials included.

Examples of actual results:
- "Do not disclose confidential data to an unknown caller." → "Do not reveal private data to an unknown caller." (cosine 0.9879).
- "Please utilise the additional facilities before you commence work." → "Please use the extra facilities before you begin work." (cosine 0.9870).
- "अपनी पहचान का सत्यापन करें और गोपनीय जानकारी न बताएं।" → "अपनी पहचान की जाँच करें और निजी जानकारी न बताएं।" (cosine 0.9868).
- "A one-use secret verification number for logging in." → related explanation "one-time verification code" (offline missed the concept).
- Three combined rewrites were rejected at cosine values 0.9253, 0.9461 and 0.9250, preserving original text. Similarity is NOT a probability of equal meaning.

## Remaining work
Run the **current** fraud test: `python run_v8_challenges.py`. Add v8_results.json to evaluation/ and update the fraud table with the actual measured results before submission if possible. Run the current lexical evaluation again if changes are made to the engine. Online dictionary and WordNet live integrations, actual Windows credential storage and full graphical rendering were not independently tested in the packaging environment. Native-speaker review of explanations and interface labels is needed, particularly Romanized and code-mixed drafts. The system is a risk-screening and plain-language aid, not authoritative fraud verification, translation, or legal advice.
