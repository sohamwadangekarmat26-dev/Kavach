"""Static UI labels, AI-assisted drafts; regional artwork is illustrative."""
from locales import LOCALES
# choose language, appearance, light, dark, original language, explanation language
RAW={
"English":("Choose your language","Appearance","Light","Dark","Original language","Explanation language"),
"Hindi":("अपनी भाषा चुनें","दिखावट","हल्का","गहरा","मूल भाषा","व्याख्या की भाषा"),
"Marathi":("आपली भाषा निवडा","दृश्यरूप","फिकट","गडद","मूळ भाषा","स्पष्टीकरणाची भाषा"),
"Tamil":("உங்கள் மொழியைத் தேர்ந்தெடுக்கவும்","தோற்றம்","ஒளி","இருள்","மூல மொழி","விளக்க மொழி"),
"Assamese":("আপোনাৰ ভাষা বাছক","দৃশ্য","পোহৰ","আন্ধাৰ","মূল ভাষা","ব্যাখ্যাৰ ভাষা"),
"Bengali":("আপনার ভাষা বেছে নিন","দৃশ্যরূপ","হালকা","গাঢ়","মূল ভাষা","ব্যাখ্যার ভাষা"),
"Bodo":("नोंथांनि राव सायख","नुथाय","गोजां","गोसोम","गुबै राव","बेखेवथिनि राव"),
"Dogri":("अपनी भाशा चुनो","रूप","हल्का","गूढ़ा","मूल भाशा","समझाने दी भाशा"),
"Gujarati":("તમારી ભાષા પસંદ કરો","દેખાવ","પ્રકાશિત","ઘેરો","મૂળ ભાષા","સમજૂતીની ભાષા"),
"Kannada":("ನಿಮ್ಮ ಭಾಷೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ","ನೋಟ","ಬೆಳಕು","ಕತ್ತಲೆ","ಮೂಲ ಭಾಷೆ","ವಿವರಣೆಯ ಭಾಷೆ"),
"Kashmiri":("Panun zaban chuniv","Soorat","Roshni","Andher","Asal zaban","Samjhavun zaban"),
"Konkani":("तुमची भास निवडात","दिसप","उजवाड","काळोख","मूळ भास","स्पश्टीकरणाची भास"),
"Maithili":("अपन भाषा चुनू","रूप","इजोत","अन्हार","मूल भाषा","व्याख्याक भाषा"),
"Malayalam":("നിങ്ങളുടെ ഭാഷ തിരഞ്ഞെടുക്കുക","രൂപം","വെളിച്ചം","ഇരുട്ട്","മൂലഭാഷ","വിശദീകരണ ഭാഷ"),
"Manipuri":("Eigi lon khanbiyu","Appearance","Mangal","Makhong","Original lon","Sandokpa lon"),
"Nepali":("आफ्नो भाषा छान्नुहोस्","दृश्य","उज्यालो","गाढा","मूल भाषा","व्याख्याको भाषा"),
"Odia":("ଆପଣଙ୍କ ଭାଷା ବାଛନ୍ତୁ","ଦୃଶ୍ୟ","ହାଲୁକା","ଗାଢ଼","ମୂଳ ଭାଷା","ବ୍ୟାଖ୍ୟାର ଭାଷା"),
"Punjabi":("ਆਪਣੀ ਭਾਸ਼ਾ ਚੁਣੋ","ਦਿੱਖ","ਹਲਕਾ","ਗੂੜ੍ਹਾ","ਮੂਲ ਭਾਸ਼ਾ","ਵਿਆਖਿਆ ਦੀ ਭਾਸ਼ਾ"),
"Sanskrit":("स्वभाषां चिनोतु","रूपम्","प्रकाशः","अन्धकारः","मूलभाषा","व्याख्याभाषा"),
"Santali":("Amak ror bachaw me","Nellok","Marsal","Ninda","Mul ror","Bujhaw ror"),
"Sindhi":("پنهنجي ٻولي چونڊيو","ڏيک","هلڪو","گهرو","اصل ٻولي","وضاحت جي ٻولي"),
"Telugu":("మీ భాషను ఎంచుకోండి","రూపం","వెలుగు","చీకటి","మూల భాష","వివరణ భాష"),
"Urdu":("اپنی زبان منتخب کریں","ظاہری شکل","روشن","گہرا","اصل زبان","وضاحت کی زبان"),
}
UI={k:dict(zip(("language","appearance","light","dark","source","target"),v,strict=True)) for k,v in RAW.items()}
GROUPS={
"mumbai":("Marathi","Konkani","English"),
"taj":("Hindi","Urdu","Dogri","Kashmiri","Nepali","Maithili","Sanskrit","Punjabi"),
"south":("Tamil","Telugu","Kannada","Malayalam"),
"kolkata":("Bengali","Odia","Santali"),
"northeast":("Assamese","Bodo","Manipuri"),
"jaipur":("Gujarati","Sindhi"),
}
REGION={lang:region for region,langs in GROUPS.items() for lang in langs}
assert set(UI)==set(LOCALES)==set(REGION)
