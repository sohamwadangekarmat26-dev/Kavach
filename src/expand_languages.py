"""Append original parallel-language draft examples; review with speakers before evaluation."""
from pathlib import Path
import json
p=Path(__file__).resolve().parent/"data"/"references.json"
refs=json.loads(p.read_text(encoding="utf-8"))[:80]
# Four short reference concepts per language: soliciting a private code,
# requesting a fee for a prize, keeping a code private, and verifying a bill.
# Several low-resource-language drafts intentionally use familiar loanwords.
# These are not independently verified translations.
entries=[
("Assamese","Assamese script",[
"আপোনাৰ বেংকৰ গোপন OTP মোক কওক।",
"পুৰস্কাৰ পাবলৈ আগতে মাচুল দিয়ক।",
"আপোনাৰ OTP কাৰো সৈতে ভাগ নকৰিব।",
"বিদ্যুতৰ বিল দিয়াৰ আগতে চৰকাৰী বা সেৱা প্ৰদানকাৰীৰ ৱেবছাইটত পৰীক্ষা কৰক।"]),
("Bengali","Bengali script",[
"আপনার ব্যাংকের গোপন OTP আমাকে বলুন।",
"পুরস্কার পেতে আগে ফি জমা দিন।",
"আপনার OTP কাউকে জানাবেন না।",
"বিদ্যুৎ বিল দেওয়ার আগে বিদ্যুৎ সংস্থার অফিসিয়াল ওয়েবসাইটে যাচাই করুন।"]),
("Bodo","Devanagari; code-mixed draft",[
"नोंथांनि बेंकनि गुपुन OTP खौ आंनो हो।",
"बान्था मोननो सिगां फीस हो।",
"नोंथांनि OTP खौ रावनोबो होनो नाङा।",
"बिजुलि बिल होनायनि सिगां अफिसियेल वेबसाइटआव नायबिजिर।"]),
("Dogri","Devanagari",[
"अपने बैंक दा गुप्त ओटीपी मिगी दस्सो।",
"इनाम पाने आस्तै पैह्लें फीस देओ।",
"अपना ओटीपी कुसै गी नेईं दस्सो।",
"बिजली दा बिल भरने शा पैह्लें कंपनी दी आधिकारिक वेबसाइट पर जांच करो।"]),
("Gujarati","Gujarati script",[
"તમારા બેંકનો ગુપ્ત OTP મને જણાવો.",
"ઇનામ મેળવવા પહેલાં ફી ભરો.",
"તમારો OTP કોઈને જણાવશો નહીં.",
"વીજળીનું બિલ ભરતાં પહેલાં વીજ કંપનીની સત્તાવાર વેબસાઇટ તપાસો."]),
("Kannada","Kannada script",[
"ನಿಮ್ಮ ಬ್ಯಾಂಕಿನ ರಹಸ್ಯ OTP ಅನ್ನು ನನಗೆ ತಿಳಿಸಿ.",
"ಬಹುಮಾನ ಪಡೆಯಲು ಮೊದಲು ಶುಲ್ಕ ಪಾವತಿಸಿ.",
"ನಿಮ್ಮ OTP ಅನ್ನು ಯಾರೊಂದಿಗೂ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ.",
"ವಿದ್ಯುತ್ ಬಿಲ್ ಪಾವತಿಸುವ ಮೊದಲು ಕಂಪನಿಯ ಅಧಿಕೃತ ವೆಬ್‌ಸೈಟ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಿ."]),
("Kashmiri","Romanized Kashmiri; code-mixed draft",[
"Panun bankuk secret OTP me waniv.",
"Inam hasil karne khatre pehlim fee diyiv.",
"Panun OTP kenh na waniv.",
"Bijli bill dine bronh official website peth check kariv."]),
("Konkani","Devanagari",[
"तुमच्या बँकेचो गुपीत OTP म्हाका सांगात.",
"इनाम मेळोवपाक पयलीं फी भरात.",
"तुमचो OTP कोणाकूय सांगू नाकात.",
"वीज बिल भरचे पयलीं कंपनीची अधिकृत वेबसायट तपासात."]),
("Maithili","Devanagari",[
"अपन बैंकक गुप्त ओटीपी हमरा बताउ।",
"इनाम पाबय लेल पहिने शुल्क जमा करू।",
"अपन ओटीपी ककरो नहि बताउ।",
"बिजली बिल भरबा सँ पहिने कम्पनीक आधिकारिक वेबसाइट पर जाँच करू।"]),
("Malayalam","Malayalam script",[
"നിങ്ങളുടെ ബാങ്കിന്റെ രഹസ്യ OTP എനിക്ക് പറയൂ.",
"സമ്മാനം ലഭിക്കാൻ ആദ്യം ഫീസ് നൽകൂ.",
"നിങ്ങളുടെ OTP ആരുമായും പങ്കിടരുത്.",
"വൈദ്യുതി ബിൽ അടയ്ക്കുന്നതിന് മുമ്പ് കമ്പനിയുടെ ഔദ്യോഗിക വെബ്‌സൈറ്റിൽ പരിശോധിക്കുക."]),
("Manipuri","Romanized Meitei; code-mixed draft",[
"Nahakki bankki secret OTP adu eingonda pibiyu.",
"Mana adu phangnanaba fee adu hanna pibiyu.",
"Nahakki OTP adu kanadabu piganu.",
"Electric bill pibagi mamangda official website aduda yengbiyu."]),
("Nepali","Devanagari",[
"आफ्नो बैंकको गोप्य OTP मलाई भन्नुहोस्।",
"पुरस्कार पाउन पहिले शुल्क तिर्नुहोस्।",
"आफ्नो OTP कसैलाई पनि नदिनुहोस्।",
"बिजुलीको बिल तिर्नुअघि सम्बन्धित कम्पनीको आधिकारिक वेबसाइटमा जाँच गर्नुहोस्।"]),
("Odia","Odia script",[
"ଆପଣଙ୍କ ବ୍ୟାଙ୍କର ଗୁପ୍ତ OTP ମୋତେ କୁହନ୍ତୁ।",
"ପୁରସ୍କାର ପାଇବା ପାଇଁ ପ୍ରଥମେ ଶୁଳ୍କ ଦିଅନ୍ତୁ।",
"ଆପଣଙ୍କ OTP କାହା ସହିତ ମଧ୍ୟ ସେୟାର କରନ୍ତୁ ନାହିଁ।",
"ବିଦ୍ୟୁତ୍ ବିଲ୍ ଦେବା ପୂର୍ବରୁ କମ୍ପାନୀର ଅଧିକୃତ ୱେବସାଇଟ୍‌ରେ ଯାଞ୍ଚ କରନ୍ତୁ।"]),
("Punjabi","Gurmukhi",[
"ਆਪਣੇ ਬੈਂਕ ਦਾ ਗੁਪਤ OTP ਮੈਨੂੰ ਦੱਸੋ।",
"ਇਨਾਮ ਲੈਣ ਲਈ ਪਹਿਲਾਂ ਫੀਸ ਭਰੋ।",
"ਆਪਣਾ OTP ਕਿਸੇ ਨੂੰ ਨਾ ਦੱਸੋ।",
"ਬਿਜਲੀ ਦਾ ਬਿੱਲ ਭਰਨ ਤੋਂ ਪਹਿਲਾਂ ਕੰਪਨੀ ਦੀ ਅਧਿਕਾਰਤ ਵੈੱਬਸਾਈਟ ਉੱਤੇ ਜਾਂਚ ਕਰੋ।"]),
("Sanskrit","Devanagari; modern technical loanwords",[
"स्वस्य वित्तकोषस्य गुप्तम् OTP मह्यं कथयतु।",
"पुरस्कारं प्राप्तुं प्रथमं शुल्कं ददातु।",
"स्वस्य OTP कस्मैचित् मा कथयतु।",
"विद्युत्शुल्कं दातुं पूर्वम् अधिकृतजालस्थले विवरणं परीक्षताम्।"]),
("Santali","Romanized Santali; code-mixed draft",[
"Amak' bank ren secret OTP ing em me.",
"Inam nam lagit' pa̱hil fee em me.",
"Amak' OTP do okoy ke ho̱ alo em.",
"Bijli bill em lahare official website re nel me."]),
("Sindhi","Perso-Arabic Sindhi",[
"پنهنجي بئنڪ جو ڳجهو او ٽي پي مون کي ٻڌايو۔",
"انعام حاصل ڪرڻ لاءِ پهرين فيس ادا ڪريو۔",
"پنهنجو او ٽي پي ڪنهن کي به نه ٻڌايو۔",
"بجلي جو بل ادا ڪرڻ کان اڳ ڪمپني جي سرڪاري ويب سائيٽ تي جاچ ڪريو۔"]),
("Telugu","Telugu script",[
"మీ బ్యాంకు రహస్య OTP నాకు చెప్పండి.",
"బహుమతి పొందడానికి ముందుగా రుసుము చెల్లించండి.",
"మీ OTP ఎవరికీ చెప్పవద్దు.",
"విద్యుత్ బిల్లు చెల్లించే ముందు కంపెనీ అధికారిక వెబ్‌సైట్‌లో తనిఖీ చేయండి."]),
("Urdu","Perso-Arabic Urdu",[
"اپنے بینک کا خفیہ او ٹی پی مجھے بتائیں۔",
"انعام حاصل کرنے کے لیے پہلے فیس ادا کریں۔",
"اپنا او ٹی پی کسی کو نہ بتائیں۔",
"بجلی کا بل ادا کرنے سے پہلے کمپنی کی سرکاری ویب سائٹ پر تصدیق کریں۔"])
]
concepts=[
("suspicious",["credential_request"],"private_code_request"),
("suspicious",["reward","payment_request"],"advance_fee_prize"),
("legitimate",[],"protective_code_advice"),
("legitimate",[],"verify_billing_source")]
for language,script,messages in entries:
    for message,(label,tags,concept) in zip(messages,concepts):
        refs.append({"id":f"ref-{len(refs)+1:03}","language":language,"label":label,
            "indicators":tags,"text":message,"script":script,"review_status":"draft_needs_native_review",
            "parallel_concept":concept,"provenance":"Original synthetic parallel-language draft (AI-assisted)"})
p.write_text(json.dumps(refs,ensure_ascii=False,indent=2),encoding="utf-8")
print(len(refs),len({r["language"] for r in refs}))
