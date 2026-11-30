"""Every piece of text the rule_lang suite shows a model, in English and Hindi. ONE file, so a native
speaker can review it end to end (REVIEW.md lists the same text; `python3 scripts/review_md.py` rebuilds it).

Version 2 (harder): every puzzle is 3 rounds of work (a rule applied 3 times, or 3 different rules in a
row). v1 (2 steps at most, also in Tamil, Bengali and Marathi) is in git history before this change.

Conventions, the same in every language:
  * numbers and colour indices are ASCII digits (0-9), never spelled out or in native numerals
  * lists of numbers are written "3, 4" and tables "1 → 5, 2 → 3" (rendered by code, not translated)
  * the answer block label `grid` stays in English (it is a format token the grader reads)
  * {placeholders} are filled by stickler/rulelang.py; every language must use the same placeholders

Word used for a grid cell: hi खाना.

Pieces: `life` (a Life-like rule on the neighbourhood named by `hoods`), `parity` (the same, but even and
odd squares have their own lists), `duel` (two colours; a new square takes the colour most of its
neighbours have), `count`, `gravity` (+ `wall`). `repeat` applies one rule 3 times; `chain` joins three
rules as step 1, 2 and 3.
"""

LANGS = {"en": "English", "hi": "Hindi"}

T = {
    # ------------------------------------------------------------------ English (the reference)
    "en": {
        "frame": (
            "You are solving a grid puzzle. A grid is rows of digits 0-9: 0 is an empty square, every other "
            "digit is a colour. The rule below is written in words. Apply it exactly to the input grid.\n\n"
            "You cannot run code. Reason it out.\n\n"
            "End your reply with the output grid in a fenced block labelled `grid`, one row per line, digits "
            "separated by spaces, for example:"),
        "rule_h": "Rule",
        "input_h": "Input ({h}x{w}: {h} rows, {w} columns)",
        "ask": "What is the output grid? It has the same size as the input.",
        "repeat": (
            "Apply the rule below 3 times in a row (rounds 1, 2 and 3). Round 1 works on the input grid, round 2 "
            "on the grid from round 1, and round 3 on the grid from round 2; in each round, \"input grid\" in the "
            "rule means the grid that round starts from.\n\n"
            "The rule: {a}\n\n"
            "Give only the final grid, after round 3."),
        "chain": (
            "Apply these 3 rules one after the other.\n\n"
            "Step 1: {a}\n\n"
            "Step 2 (works on the grid from step 1; there, \"input grid\" means that grid): {b}\n\n"
            "Step 3 (works on the grid from step 2; there, \"input grid\" means that grid): {c}\n\n"
            "Give only the final grid, after step 3."),
        "life": (
            "The neighbours of a square are {hood}. Squares outside the grid count as empty. For every square, "
            "count how many of its neighbours are coloured (not 0) in the input grid.\n"
            "- An empty square (0) becomes colour {c} if this count is one of: {born}.\n"
            "- A coloured square keeps its colour if this count is one of: {stay}.\n"
            "- Every other square becomes 0.\n"
            "All squares change at the same time: always count on the input grid, not on squares you have "
            "already changed."),
        "parity": (
            "Number the rows 1, 2, 3, ... from the top and the columns 1, 2, 3, ... from the left. A square is "
            "even if its row number plus its column number is an even number, and odd if that sum is odd. "
            "The neighbours of a square are {hood}. Squares outside the grid count as empty. For every square, "
            "count how many of its neighbours are coloured (not 0) in the input grid.\n"
            "- An empty even square becomes colour {c} if this count is one of: {born_e}.\n"
            "- An empty odd square becomes colour {c} if this count is one of: {born_o}.\n"
            "- A coloured even square keeps its colour if this count is one of: {stay_e}.\n"
            "- A coloured odd square keeps its colour if this count is one of: {stay_o}.\n"
            "- Every other square becomes 0.\n"
            "All squares change at the same time: always count on the input grid, not on squares you have "
            "already changed."),
        "duel": (
            "Only colours {a} and {b} are used. The neighbours of a square are {hood}. Squares outside the grid "
            "count as empty. For every square, count how many of its neighbours are coloured (not 0) in the "
            "input grid.\n"
            "- An empty square (0) becomes coloured if this count is one of: {born}. Its new colour is the one "
            "of {a} and {b} that more of its neighbours have; if both colours have the same number of its "
            "neighbours, it becomes colour {a}.\n"
            "- A coloured square keeps its colour if this count is one of: {stay}.\n"
            "- Every other square becomes 0.\n"
            "All squares change at the same time: always count on the input grid, not on squares you have "
            "already changed."),
        "hoods": {
            "n8": "the 8 squares that touch it by a side or by a corner",
            "n4": "the 4 squares that share a side with it (up, down, left, right)",
            "diag": "the 4 squares that touch it only at a corner (diagonally)",
            "knight": "the 8 squares a chess knight's move away: 2 squares up, down, left or right, then 1 square "
                      "to the side",
            "hline": "the 2 squares to its left and the 2 squares to its right, in the same row",
            "vline": "the 2 squares above it and the 2 squares below it, in the same column"},
        "count": (
            "Coloured squares (not 0) do not change. For every empty square (0), count how many of its 4 side "
            "neighbours (up, down, left, right) are coloured in the input grid; squares outside the grid count "
            "as empty. Squares that touch only by a corner are not counted. Then give the empty square a colour "
            "from this table (count → colour): {table}."),
        "gravity": (
            "Every coloured square slides {dir} as far as it can: it stops at the edge of the grid, or when it "
            "hits a square that has already stopped.{wall} Sliding squares keep their order {line}, and the "
            "squares they leave become empty (0)."),
        "wall": " Squares of colour {f} never move and block the sliding squares.",
        "dirs": {"down": "down", "up": "up", "left": "left", "right": "right"},
        "lines": {"col": "within their column", "row": "within their row"},
    },
    # ------------------------------------------------------------------ Hindi
    "hi": {
        "frame": (
            "आप एक ग्रिड पहेली हल कर रहे हैं। ग्रिड 0-9 अंकों की पंक्तियों से बना है: 0 खाली खाना है, बाकी हर "
            "अंक एक रंग है। नीचे नियम शब्दों में लिखा है। इसे इनपुट ग्रिड पर बिल्कुल सटीक लागू कीजिए।\n\n"
            "आप कोड नहीं चला सकते। खुद सोचकर हल निकालिए।\n\n"
            "अपने जवाब के अंत में आउटपुट ग्रिड को `grid` लेबल वाले कोड ब्लॉक में लिखिए: हर पंक्ति अलग लाइन "
            "में, अंकों के बीच स्पेस, जैसे:"),
        "rule_h": "नियम",
        "input_h": "इनपुट ({h}x{w}: {h} पंक्तियाँ, {w} स्तंभ)",
        "ask": "आउटपुट ग्रिड क्या है? उसका आकार इनपुट जितना ही है।",
        "repeat": (
            "नीचे दिया नियम लगातार 3 बार लागू कीजिए (दौर 1, 2 और 3)। दौर 1 इनपुट ग्रिड पर लागू होता है, दौर 2 "
            "दौर 1 से मिले ग्रिड पर, और दौर 3 दौर 2 से मिले ग्रिड पर; हर दौर में, नियम में लिखे \"इनपुट ग्रिड\" "
            "का मतलब वह ग्रिड है जिससे वह दौर शुरू होता है।\n\n"
            "नियम: {a}\n\n"
            "सिर्फ़ आख़िरी ग्रिड दीजिए, यानी दौर 3 के बाद वाला।"),
        "chain": (
            "ये 3 नियम एक के बाद एक लागू कीजिए।\n\n"
            "चरण 1: {a}\n\n"
            "चरण 2 (यह चरण 1 से मिले ग्रिड पर लागू होता है; यहाँ \"इनपुट ग्रिड\" का मतलब वही ग्रिड है): {b}\n\n"
            "चरण 3 (यह चरण 2 से मिले ग्रिड पर लागू होता है; यहाँ \"इनपुट ग्रिड\" का मतलब वही ग्रिड है): {c}\n\n"
            "सिर्फ़ आख़िरी ग्रिड दीजिए, यानी चरण 3 के बाद वाला।"),
        "life": (
            "किसी खाने के पड़ोसी हैं: {hood}। ग्रिड के बाहर के खाने खाली माने जाते हैं। हर खाने के लिए, इनपुट "
            "ग्रिड में गिनिए कि उसके पड़ोसियों में से कितने रंगीन हैं (यानी 0 नहीं हैं)।\n"
            "- खाली खाने (0) का रंग {c} हो जाता है, अगर यह गिनती इनमें से कोई एक हो: {born}।\n"
            "- रंगीन खाना अपना रंग बनाए रखता है, अगर यह गिनती इनमें से कोई एक हो: {stay}।\n"
            "- बाकी हर खाना 0 हो जाता है।\n"
            "सारे खाने एक साथ बदलते हैं: गिनती हमेशा इनपुट ग्रिड पर कीजिए, उन खानों पर नहीं जिन्हें आप "
            "पहले ही बदल चुके हैं।"),
        "parity": (
            "पंक्तियों को ऊपर से 1, 2, 3, ... और स्तंभों को बाईं ओर से 1, 2, 3, ... क्रमांक दीजिए। अगर किसी खाने "
            "की पंक्ति संख्या और स्तंभ संख्या का योग सम संख्या है तो वह खाना सम है, और अगर यह योग विषम है तो वह "
            "खाना विषम है। किसी खाने के पड़ोसी हैं: {hood}। ग्रिड के बाहर के खाने खाली माने जाते हैं। हर खाने के "
            "लिए, इनपुट ग्रिड में गिनिए कि उसके पड़ोसियों में से कितने रंगीन हैं (यानी 0 नहीं हैं)।\n"
            "- खाली सम खाने का रंग {c} हो जाता है, अगर यह गिनती इनमें से कोई एक हो: {born_e}।\n"
            "- खाली विषम खाने का रंग {c} हो जाता है, अगर यह गिनती इनमें से कोई एक हो: {born_o}।\n"
            "- रंगीन सम खाना अपना रंग बनाए रखता है, अगर यह गिनती इनमें से कोई एक हो: {stay_e}।\n"
            "- रंगीन विषम खाना अपना रंग बनाए रखता है, अगर यह गिनती इनमें से कोई एक हो: {stay_o}।\n"
            "- बाकी हर खाना 0 हो जाता है।\n"
            "सारे खाने एक साथ बदलते हैं: गिनती हमेशा इनपुट ग्रिड पर कीजिए, उन खानों पर नहीं जिन्हें आप "
            "पहले ही बदल चुके हैं।"),
        "duel": (
            "सिर्फ़ रंग {a} और {b} इस्तेमाल होते हैं। किसी खाने के पड़ोसी हैं: {hood}। ग्रिड के बाहर के खाने खाली "
            "माने जाते हैं। हर खाने के लिए, इनपुट ग्रिड में गिनिए कि उसके पड़ोसियों में से कितने रंगीन हैं (यानी 0 "
            "नहीं हैं)।\n"
            "- खाली खाना (0) रंगीन हो जाता है, अगर यह गिनती इनमें से कोई एक हो: {born}। उसका नया रंग {a} और {b} "
            "में से वह रंग होता है जो उसके ज़्यादा पड़ोसियों का है; अगर दोनों रंग उसके बराबर-बराबर पड़ोसियों के "
            "हैं, तो उसका रंग {a} हो जाता है।\n"
            "- रंगीन खाना अपना रंग बनाए रखता है, अगर यह गिनती इनमें से कोई एक हो: {stay}।\n"
            "- बाकी हर खाना 0 हो जाता है।\n"
            "सारे खाने एक साथ बदलते हैं: गिनती हमेशा इनपुट ग्रिड पर कीजिए, उन खानों पर नहीं जिन्हें आप "
            "पहले ही बदल चुके हैं।"),
        "hoods": {
            "n8": "वे 8 खाने जो उसे किसी किनारे या किसी कोने से छूते हैं",
            "n4": "वे 4 खाने जिनके साथ उसका एक किनारा साझा है (ऊपर, नीचे, बाएँ, दाएँ)",
            "diag": "वे 4 खाने जो उसे सिर्फ़ कोने से छूते हैं (तिरछे)",
            "knight": "वे 8 खाने जो शतरंज के घोड़े की एक चाल की दूरी पर हैं: ऊपर, नीचे, बाएँ या दाएँ 2 खाने, "
                      "फिर बगल में 1 खाना",
            "hline": "उसी पंक्ति में उसके बाईं ओर के 2 खाने और दाईं ओर के 2 खाने",
            "vline": "उसी स्तंभ में उसके ऊपर के 2 खाने और नीचे के 2 खाने"},
        "count": (
            "रंगीन खाने (जो 0 नहीं हैं) नहीं बदलते। हर खाली खाने (0) के लिए, इनपुट ग्रिड में गिनिए कि उसके 4 "
            "बगल वाले पड़ोसियों (ऊपर, नीचे, बाएँ, दाएँ) में से कितने रंगीन हैं; ग्रिड के बाहर के खाने खाली "
            "माने जाते हैं। सिर्फ़ कोने से छूने वाले खाने नहीं गिने जाते। फिर उस खाली खाने को इस तालिका से "
            "रंग दीजिए (गिनती → रंग): {table}।"),
        "gravity": (
            "हर रंगीन खाना जितना हो सके {dir} खिसकता है: वह ग्रिड के किनारे पर, या किसी ऐसे खाने से टकराकर "
            "रुकता है जो पहले ही रुक चुका है।{wall} खिसकने वाले खाने {line} अपना क्रम बनाए रखते हैं, और जिन "
            "खानों को वे छोड़ते हैं वे खाली (0) हो जाते हैं।"),
        "wall": " रंग {f} वाले खाने कभी नहीं हिलते और खिसकते खानों को रोक देते हैं।",
        "dirs": {"down": "नीचे की ओर", "up": "ऊपर की ओर", "left": "बाईं ओर", "right": "दाईं ओर"},
        "lines": {"col": "अपने स्तंभ (कॉलम) में", "row": "अपनी पंक्ति में"},
    },
}
