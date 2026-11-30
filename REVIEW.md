# rule_lang: templates for native-speaker review

Every sentence the `rule_lang` suite (v2: 3 rounds per puzzle) shows a model, in English and Hindi. The source is
[`stickler/rulelang_templates.py`](stickler/rulelang_templates.py); this file is generated from it by
`python3 scripts/review_md.py`, so edit the .py file, not this one.

**What to check, per language:** is it natural, correct, and does it say exactly what the English says
(no rule detail lost or added)? Rules kept on purpose: numbers and colours stay as ASCII digits, lists are
`3, 4`, tables are `1 → 5`, the block label `grid` stays in English. `{name}` is a placeholder the code fills.

| Language | Reviewer | Status |
| --- | --- | --- |
| English | | reference |
| Hindi | | not reviewed yet |

**Spots the author was least sure of** (please look at these first):

- Word for a grid cell: hi खाना. Is it the natural word for a square of a grid?
- `hoods`, knight: is the chess-knight description clear and exact (2 squares one way, then 1 to the side)?
- `life`: the {hood} phrase is dropped into a sentence; check the grammar works for all six phrases.
- `parity`: सम / विषम for even / odd squares, and `क्रमांक दीजिए` for 'number the rows'.
- `duel`: `बराबर-बराबर पड़ोसियों` for 'the same number of its neighbours' (the tie rule).
- `repeat`: दौर for 'round'.
- `स्तंभ` for column (gravity adds `(कॉलम)`). `grid` is transliterated (ग्रिड).

Tamil, Bengali and Marathi (v1 only) are in git history; v2 is English and Hindi.

## `frame`: instructions at the top of every prompt (an example grid block follows it)

**English (en)**

```text
You are solving a grid puzzle. A grid is rows of digits 0-9: 0 is an empty square, every other digit is a colour. The rule below is written in words. Apply it exactly to the input grid.

You cannot run code. Reason it out.

End your reply with the output grid in a fenced block labelled `grid`, one row per line, digits separated by spaces, for example:
```

**Hindi (hi)**

```text
आप एक ग्रिड पहेली हल कर रहे हैं। ग्रिड 0-9 अंकों की पंक्तियों से बना है: 0 खाली खाना है, बाकी हर अंक एक रंग है। नीचे नियम शब्दों में लिखा है। इसे इनपुट ग्रिड पर बिल्कुल सटीक लागू कीजिए।

आप कोड नहीं चला सकते। खुद सोचकर हल निकालिए।

अपने जवाब के अंत में आउटपुट ग्रिड को `grid` लेबल वाले कोड ब्लॉक में लिखिए: हर पंक्ति अलग लाइन में, अंकों के बीच स्पेस, जैसे:
```

## `rule_h`: heading above the rule

**English (en)**

```text
Rule
```

**Hindi (hi)**

```text
नियम
```

## `input_h`: heading above the input grid

**English (en)**

```text
Input ({h}x{w}: {h} rows, {w} columns)
```

**Hindi (hi)**

```text
इनपुट ({h}x{w}: {h} पंक्तियाँ, {w} स्तंभ)
```

## `ask`: the final question

**English (en)**

```text
What is the output grid? It has the same size as the input.
```

**Hindi (hi)**

```text
आउटपुट ग्रिड क्या है? उसका आकार इनपुट जितना ही है।
```

## `repeat`: applies one rule 3 times in a row ({a} is the rule text)

**English (en)**

```text
Apply the rule below 3 times in a row (rounds 1, 2 and 3). Round 1 works on the input grid, round 2 on the grid from round 1, and round 3 on the grid from round 2; in each round, "input grid" in the rule means the grid that round starts from.

The rule: {a}

Give only the final grid, after round 3.
```

**Hindi (hi)**

```text
नीचे दिया नियम लगातार 3 बार लागू कीजिए (दौर 1, 2 और 3)। दौर 1 इनपुट ग्रिड पर लागू होता है, दौर 2 दौर 1 से मिले ग्रिड पर, और दौर 3 दौर 2 से मिले ग्रिड पर; हर दौर में, नियम में लिखे "इनपुट ग्रिड" का मतलब वह ग्रिड है जिससे वह दौर शुरू होता है।

नियम: {a}

सिर्फ़ आख़िरी ग्रिड दीजिए, यानी दौर 3 के बाद वाला।
```

## `chain`: joins three rules as step 1, 2 and 3 ({a}, {b}, {c} are rule texts)

**English (en)**

```text
Apply these 3 rules one after the other.

Step 1: {a}

Step 2 (works on the grid from step 1; there, "input grid" means that grid): {b}

Step 3 (works on the grid from step 2; there, "input grid" means that grid): {c}

Give only the final grid, after step 3.
```

**Hindi (hi)**

```text
ये 3 नियम एक के बाद एक लागू कीजिए।

चरण 1: {a}

चरण 2 (यह चरण 1 से मिले ग्रिड पर लागू होता है; यहाँ "इनपुट ग्रिड" का मतलब वही ग्रिड है): {b}

चरण 3 (यह चरण 2 से मिले ग्रिड पर लागू होता है; यहाँ "इनपुट ग्रिड" का मतलब वही ग्रिड है): {c}

सिर्फ़ आख़िरी ग्रिड दीजिए, यानी चरण 3 के बाद वाला।
```

## `life`: Life-like rule; {hood} is one of the neighbourhoods below

**English (en)**

```text
The neighbours of a square are {hood}. Squares outside the grid count as empty. For every square, count how many of its neighbours are coloured (not 0) in the input grid.
- An empty square (0) becomes colour {c} if this count is one of: {born}.
- A coloured square keeps its colour if this count is one of: {stay}.
- Every other square becomes 0.
All squares change at the same time: always count on the input grid, not on squares you have already changed.
```

**Hindi (hi)**

```text
किसी खाने के पड़ोसी हैं: {hood}। ग्रिड के बाहर के खाने खाली माने जाते हैं। हर खाने के लिए, इनपुट ग्रिड में गिनिए कि उसके पड़ोसियों में से कितने रंगीन हैं (यानी 0 नहीं हैं)।
- खाली खाने (0) का रंग {c} हो जाता है, अगर यह गिनती इनमें से कोई एक हो: {born}।
- रंगीन खाना अपना रंग बनाए रखता है, अगर यह गिनती इनमें से कोई एक हो: {stay}।
- बाकी हर खाना 0 हो जाता है।
सारे खाने एक साथ बदलते हैं: गिनती हमेशा इनपुट ग्रिड पर कीजिए, उन खानों पर नहीं जिन्हें आप पहले ही बदल चुके हैं।
```

## `parity`: Life-like rule with separate lists for even and odd squares (row number + column number)

**English (en)**

```text
Number the rows 1, 2, 3, ... from the top and the columns 1, 2, 3, ... from the left. A square is even if its row number plus its column number is an even number, and odd if that sum is odd. The neighbours of a square are {hood}. Squares outside the grid count as empty. For every square, count how many of its neighbours are coloured (not 0) in the input grid.
- An empty even square becomes colour {c} if this count is one of: {born_e}.
- An empty odd square becomes colour {c} if this count is one of: {born_o}.
- A coloured even square keeps its colour if this count is one of: {stay_e}.
- A coloured odd square keeps its colour if this count is one of: {stay_o}.
- Every other square becomes 0.
All squares change at the same time: always count on the input grid, not on squares you have already changed.
```

**Hindi (hi)**

```text
पंक्तियों को ऊपर से 1, 2, 3, ... और स्तंभों को बाईं ओर से 1, 2, 3, ... क्रमांक दीजिए। अगर किसी खाने की पंक्ति संख्या और स्तंभ संख्या का योग सम संख्या है तो वह खाना सम है, और अगर यह योग विषम है तो वह खाना विषम है। किसी खाने के पड़ोसी हैं: {hood}। ग्रिड के बाहर के खाने खाली माने जाते हैं। हर खाने के लिए, इनपुट ग्रिड में गिनिए कि उसके पड़ोसियों में से कितने रंगीन हैं (यानी 0 नहीं हैं)।
- खाली सम खाने का रंग {c} हो जाता है, अगर यह गिनती इनमें से कोई एक हो: {born_e}।
- खाली विषम खाने का रंग {c} हो जाता है, अगर यह गिनती इनमें से कोई एक हो: {born_o}।
- रंगीन सम खाना अपना रंग बनाए रखता है, अगर यह गिनती इनमें से कोई एक हो: {stay_e}।
- रंगीन विषम खाना अपना रंग बनाए रखता है, अगर यह गिनती इनमें से कोई एक हो: {stay_o}।
- बाकी हर खाना 0 हो जाता है।
सारे खाने एक साथ बदलते हैं: गिनती हमेशा इनपुट ग्रिड पर कीजिए, उन खानों पर नहीं जिन्हें आप पहले ही बदल चुके हैं।
```

## `duel`: two-colour Life-like rule; a new square takes the colour most of its neighbours have, ties go to {a}

**English (en)**

```text
Only colours {a} and {b} are used. The neighbours of a square are {hood}. Squares outside the grid count as empty. For every square, count how many of its neighbours are coloured (not 0) in the input grid.
- An empty square (0) becomes coloured if this count is one of: {born}. Its new colour is the one of {a} and {b} that more of its neighbours have; if both colours have the same number of its neighbours, it becomes colour {a}.
- A coloured square keeps its colour if this count is one of: {stay}.
- Every other square becomes 0.
All squares change at the same time: always count on the input grid, not on squares you have already changed.
```

**Hindi (hi)**

```text
सिर्फ़ रंग {a} और {b} इस्तेमाल होते हैं। किसी खाने के पड़ोसी हैं: {hood}। ग्रिड के बाहर के खाने खाली माने जाते हैं। हर खाने के लिए, इनपुट ग्रिड में गिनिए कि उसके पड़ोसियों में से कितने रंगीन हैं (यानी 0 नहीं हैं)।
- खाली खाना (0) रंगीन हो जाता है, अगर यह गिनती इनमें से कोई एक हो: {born}। उसका नया रंग {a} और {b} में से वह रंग होता है जो उसके ज़्यादा पड़ोसियों का है; अगर दोनों रंग उसके बराबर-बराबर पड़ोसियों के हैं, तो उसका रंग {a} हो जाता है।
- रंगीन खाना अपना रंग बनाए रखता है, अगर यह गिनती इनमें से कोई एक हो: {stay}।
- बाकी हर खाना 0 हो जाता है।
सारे खाने एक साथ बदलते हैं: गिनती हमेशा इनपुट ग्रिड पर कीजिए, उन खानों पर नहीं जिन्हें आप पहले ही बदल चुके हैं।
```

## `hoods`: neighbourhoods, put into {hood}

**English (en)**

- `n8`: the 8 squares that touch it by a side or by a corner
- `n4`: the 4 squares that share a side with it (up, down, left, right)
- `diag`: the 4 squares that touch it only at a corner (diagonally)
- `knight`: the 8 squares a chess knight's move away: 2 squares up, down, left or right, then 1 square to the side
- `hline`: the 2 squares to its left and the 2 squares to its right, in the same row
- `vline`: the 2 squares above it and the 2 squares below it, in the same column

**Hindi (hi)**

- `n8`: वे 8 खाने जो उसे किसी किनारे या किसी कोने से छूते हैं
- `n4`: वे 4 खाने जिनके साथ उसका एक किनारा साझा है (ऊपर, नीचे, बाएँ, दाएँ)
- `diag`: वे 4 खाने जो उसे सिर्फ़ कोने से छूते हैं (तिरछे)
- `knight`: वे 8 खाने जो शतरंज के घोड़े की एक चाल की दूरी पर हैं: ऊपर, नीचे, बाएँ या दाएँ 2 खाने, फिर बगल में 1 खाना
- `hline`: उसी पंक्ति में उसके बाईं ओर के 2 खाने और दाईं ओर के 2 खाने
- `vline`: उसी स्तंभ में उसके ऊपर के 2 खाने और नीचे के 2 खाने

## `count`: colour empty squares by number of filled side neighbours

**English (en)**

```text
Coloured squares (not 0) do not change. For every empty square (0), count how many of its 4 side neighbours (up, down, left, right) are coloured in the input grid; squares outside the grid count as empty. Squares that touch only by a corner are not counted. Then give the empty square a colour from this table (count → colour): {table}.
```

**Hindi (hi)**

```text
रंगीन खाने (जो 0 नहीं हैं) नहीं बदलते। हर खाली खाने (0) के लिए, इनपुट ग्रिड में गिनिए कि उसके 4 बगल वाले पड़ोसियों (ऊपर, नीचे, बाएँ, दाएँ) में से कितने रंगीन हैं; ग्रिड के बाहर के खाने खाली माने जाते हैं। सिर्फ़ कोने से छूने वाले खाने नहीं गिने जाते। फिर उस खाली खाने को इस तालिका से रंग दीजिए (गिनती → रंग): {table}।
```

## `gravity`: slide one way

**English (en)**

```text
Every coloured square slides {dir} as far as it can: it stops at the edge of the grid, or when it hits a square that has already stopped.{wall} Sliding squares keep their order {line}, and the squares they leave become empty (0).
```

**Hindi (hi)**

```text
हर रंगीन खाना जितना हो सके {dir} खिसकता है: वह ग्रिड के किनारे पर, या किसी ऐसे खाने से टकराकर रुकता है जो पहले ही रुक चुका है।{wall} खिसकने वाले खाने {line} अपना क्रम बनाए रखते हैं, और जिन खानों को वे छोड़ते हैं वे खाली (0) हो जाते हैं।
```

## `wall`: added to gravity when one colour is a fixed wall

**English (en)**

```text
 Squares of colour {f} never move and block the sliding squares.
```

**Hindi (hi)**

```text
 रंग {f} वाले खाने कभी नहीं हिलते और खिसकते खानों को रोक देते हैं।
```

## `dirs`: slide directions, put into {dir}

**English (en)**

- `down`: down
- `up`: up
- `left`: left
- `right`: right

**Hindi (hi)**

- `down`: नीचे की ओर
- `up`: ऊपर की ओर
- `left`: बाईं ओर
- `right`: दाईं ओर

## `lines`: put into {line} (column for up/down, row for left/right)

**English (en)**

- `col`: within their column
- `row`: within their row

**Hindi (hi)**

- `col`: अपने स्तंभ (कॉलम) में
- `row`: अपनी पंक्ति में

## Filled-in examples (one puzzle per family, seed 0; more neighbourhoods for hood3 seeds 1, 3, 7)

### hood3 (`hood3-giant/0`)

**English**

```text
Apply the rule below 3 times in a row (rounds 1, 2 and 3). Round 1 works on the input grid, round 2 on the grid from round 1, and round 3 on the grid from round 2; in each round, "input grid" in the rule means the grid that round starts from.

The rule: The neighbours of a square are the 8 squares a chess knight's move away: 2 squares up, down, left or right, then 1 square to the side. Squares outside the grid count as empty. For every square, count how many of its neighbours are coloured (not 0) in the input grid.
- An empty square (0) becomes colour 7 if this count is one of: 2, 7.
- A coloured square keeps its colour if this count is one of: 0, 5.
- Every other square becomes 0.
All squares change at the same time: always count on the input grid, not on squares you have already changed.

Give only the final grid, after round 3.
```

**Hindi**

```text
नीचे दिया नियम लगातार 3 बार लागू कीजिए (दौर 1, 2 और 3)। दौर 1 इनपुट ग्रिड पर लागू होता है, दौर 2 दौर 1 से मिले ग्रिड पर, और दौर 3 दौर 2 से मिले ग्रिड पर; हर दौर में, नियम में लिखे "इनपुट ग्रिड" का मतलब वह ग्रिड है जिससे वह दौर शुरू होता है।

नियम: किसी खाने के पड़ोसी हैं: वे 8 खाने जो शतरंज के घोड़े की एक चाल की दूरी पर हैं: ऊपर, नीचे, बाएँ या दाएँ 2 खाने, फिर बगल में 1 खाना। ग्रिड के बाहर के खाने खाली माने जाते हैं। हर खाने के लिए, इनपुट ग्रिड में गिनिए कि उसके पड़ोसियों में से कितने रंगीन हैं (यानी 0 नहीं हैं)।
- खाली खाने (0) का रंग 7 हो जाता है, अगर यह गिनती इनमें से कोई एक हो: 2, 7।
- रंगीन खाना अपना रंग बनाए रखता है, अगर यह गिनती इनमें से कोई एक हो: 0, 5।
- बाकी हर खाना 0 हो जाता है।
सारे खाने एक साथ बदलते हैं: गिनती हमेशा इनपुट ग्रिड पर कीजिए, उन खानों पर नहीं जिन्हें आप पहले ही बदल चुके हैं।

सिर्फ़ आख़िरी ग्रिड दीजिए, यानी दौर 3 के बाद वाला।
```

### parity3 (`parity3-giant/0`)

**English**

```text
Apply the rule below 3 times in a row (rounds 1, 2 and 3). Round 1 works on the input grid, round 2 on the grid from round 1, and round 3 on the grid from round 2; in each round, "input grid" in the rule means the grid that round starts from.

The rule: Number the rows 1, 2, 3, ... from the top and the columns 1, 2, 3, ... from the left. A square is even if its row number plus its column number is an even number, and odd if that sum is odd. The neighbours of a square are the 2 squares to its left and the 2 squares to its right, in the same row. Squares outside the grid count as empty. For every square, count how many of its neighbours are coloured (not 0) in the input grid.
- An empty even square becomes colour 7 if this count is one of: 2, 3.
- An empty odd square becomes colour 7 if this count is one of: 4.
- A coloured even square keeps its colour if this count is one of: 1, 2, 4.
- A coloured odd square keeps its colour if this count is one of: 0, 1, 4.
- Every other square becomes 0.
All squares change at the same time: always count on the input grid, not on squares you have already changed.

Give only the final grid, after round 3.
```

**Hindi**

```text
नीचे दिया नियम लगातार 3 बार लागू कीजिए (दौर 1, 2 और 3)। दौर 1 इनपुट ग्रिड पर लागू होता है, दौर 2 दौर 1 से मिले ग्रिड पर, और दौर 3 दौर 2 से मिले ग्रिड पर; हर दौर में, नियम में लिखे "इनपुट ग्रिड" का मतलब वह ग्रिड है जिससे वह दौर शुरू होता है।

नियम: पंक्तियों को ऊपर से 1, 2, 3, ... और स्तंभों को बाईं ओर से 1, 2, 3, ... क्रमांक दीजिए। अगर किसी खाने की पंक्ति संख्या और स्तंभ संख्या का योग सम संख्या है तो वह खाना सम है, और अगर यह योग विषम है तो वह खाना विषम है। किसी खाने के पड़ोसी हैं: उसी पंक्ति में उसके बाईं ओर के 2 खाने और दाईं ओर के 2 खाने। ग्रिड के बाहर के खाने खाली माने जाते हैं। हर खाने के लिए, इनपुट ग्रिड में गिनिए कि उसके पड़ोसियों में से कितने रंगीन हैं (यानी 0 नहीं हैं)।
- खाली सम खाने का रंग 7 हो जाता है, अगर यह गिनती इनमें से कोई एक हो: 2, 3।
- खाली विषम खाने का रंग 7 हो जाता है, अगर यह गिनती इनमें से कोई एक हो: 4।
- रंगीन सम खाना अपना रंग बनाए रखता है, अगर यह गिनती इनमें से कोई एक हो: 1, 2, 4।
- रंगीन विषम खाना अपना रंग बनाए रखता है, अगर यह गिनती इनमें से कोई एक हो: 0, 1, 4।
- बाकी हर खाना 0 हो जाता है।
सारे खाने एक साथ बदलते हैं: गिनती हमेशा इनपुट ग्रिड पर कीजिए, उन खानों पर नहीं जिन्हें आप पहले ही बदल चुके हैं।

सिर्फ़ आख़िरी ग्रिड दीजिए, यानी दौर 3 के बाद वाला।
```

### duel3 (`duel3-giant/0`)

**English**

```text
Apply the rule below 3 times in a row (rounds 1, 2 and 3). Round 1 works on the input grid, round 2 on the grid from round 1, and round 3 on the grid from round 2; in each round, "input grid" in the rule means the grid that round starts from.

The rule: Only colours 7 and 4 are used. The neighbours of a square are the 2 squares to its left and the 2 squares to its right, in the same row. Squares outside the grid count as empty. For every square, count how many of its neighbours are coloured (not 0) in the input grid.
- An empty square (0) becomes coloured if this count is one of: 2, 4. Its new colour is the one of 7 and 4 that more of its neighbours have; if both colours have the same number of its neighbours, it becomes colour 7.
- A coloured square keeps its colour if this count is one of: 2, 4.
- Every other square becomes 0.
All squares change at the same time: always count on the input grid, not on squares you have already changed.

Give only the final grid, after round 3.
```

**Hindi**

```text
नीचे दिया नियम लगातार 3 बार लागू कीजिए (दौर 1, 2 और 3)। दौर 1 इनपुट ग्रिड पर लागू होता है, दौर 2 दौर 1 से मिले ग्रिड पर, और दौर 3 दौर 2 से मिले ग्रिड पर; हर दौर में, नियम में लिखे "इनपुट ग्रिड" का मतलब वह ग्रिड है जिससे वह दौर शुरू होता है।

नियम: सिर्फ़ रंग 7 और 4 इस्तेमाल होते हैं। किसी खाने के पड़ोसी हैं: उसी पंक्ति में उसके बाईं ओर के 2 खाने और दाईं ओर के 2 खाने। ग्रिड के बाहर के खाने खाली माने जाते हैं। हर खाने के लिए, इनपुट ग्रिड में गिनिए कि उसके पड़ोसियों में से कितने रंगीन हैं (यानी 0 नहीं हैं)।
- खाली खाना (0) रंगीन हो जाता है, अगर यह गिनती इनमें से कोई एक हो: 2, 4। उसका नया रंग 7 और 4 में से वह रंग होता है जो उसके ज़्यादा पड़ोसियों का है; अगर दोनों रंग उसके बराबर-बराबर पड़ोसियों के हैं, तो उसका रंग 7 हो जाता है।
- रंगीन खाना अपना रंग बनाए रखता है, अगर यह गिनती इनमें से कोई एक हो: 2, 4।
- बाकी हर खाना 0 हो जाता है।
सारे खाने एक साथ बदलते हैं: गिनती हमेशा इनपुट ग्रिड पर कीजिए, उन खानों पर नहीं जिन्हें आप पहले ही बदल चुके हैं।

सिर्फ़ आख़िरी ग्रिड दीजिए, यानी दौर 3 के बाद वाला।
```

### slide_life_count (`slide_life_count-giant/0`)

**English**

```text
Apply these 3 rules one after the other.

Step 1: Every coloured square slides left as far as it can: it stops at the edge of the grid, or when it hits a square that has already stopped. Squares of colour 1 never move and block the sliding squares. Sliding squares keep their order within their row, and the squares they leave become empty (0).

Step 2 (works on the grid from step 1; there, "input grid" means that grid): The neighbours of a square are the 4 squares that share a side with it (up, down, left, right). Squares outside the grid count as empty. For every square, count how many of its neighbours are coloured (not 0) in the input grid.
- An empty square (0) becomes colour 8 if this count is one of: 1.
- A coloured square keeps its colour if this count is one of: 1, 3, 4.
- Every other square becomes 0.
All squares change at the same time: always count on the input grid, not on squares you have already changed.

Step 3 (works on the grid from step 2; there, "input grid" means that grid): Coloured squares (not 0) do not change. For every empty square (0), count how many of its 4 side neighbours (up, down, left, right) are coloured in the input grid; squares outside the grid count as empty. Squares that touch only by a corner are not counted. Then give the empty square a colour from this table (count → colour): 0 → 0, 1 → 4, 2 → 3, 3 → 7, 4 → 9.

Give only the final grid, after step 3.
```

**Hindi**

```text
ये 3 नियम एक के बाद एक लागू कीजिए।

चरण 1: हर रंगीन खाना जितना हो सके बाईं ओर खिसकता है: वह ग्रिड के किनारे पर, या किसी ऐसे खाने से टकराकर रुकता है जो पहले ही रुक चुका है। रंग 1 वाले खाने कभी नहीं हिलते और खिसकते खानों को रोक देते हैं। खिसकने वाले खाने अपनी पंक्ति में अपना क्रम बनाए रखते हैं, और जिन खानों को वे छोड़ते हैं वे खाली (0) हो जाते हैं।

चरण 2 (यह चरण 1 से मिले ग्रिड पर लागू होता है; यहाँ "इनपुट ग्रिड" का मतलब वही ग्रिड है): किसी खाने के पड़ोसी हैं: वे 4 खाने जिनके साथ उसका एक किनारा साझा है (ऊपर, नीचे, बाएँ, दाएँ)। ग्रिड के बाहर के खाने खाली माने जाते हैं। हर खाने के लिए, इनपुट ग्रिड में गिनिए कि उसके पड़ोसियों में से कितने रंगीन हैं (यानी 0 नहीं हैं)।
- खाली खाने (0) का रंग 8 हो जाता है, अगर यह गिनती इनमें से कोई एक हो: 1।
- रंगीन खाना अपना रंग बनाए रखता है, अगर यह गिनती इनमें से कोई एक हो: 1, 3, 4।
- बाकी हर खाना 0 हो जाता है।
सारे खाने एक साथ बदलते हैं: गिनती हमेशा इनपुट ग्रिड पर कीजिए, उन खानों पर नहीं जिन्हें आप पहले ही बदल चुके हैं।

चरण 3 (यह चरण 2 से मिले ग्रिड पर लागू होता है; यहाँ "इनपुट ग्रिड" का मतलब वही ग्रिड है): रंगीन खाने (जो 0 नहीं हैं) नहीं बदलते। हर खाली खाने (0) के लिए, इनपुट ग्रिड में गिनिए कि उसके 4 बगल वाले पड़ोसियों (ऊपर, नीचे, बाएँ, दाएँ) में से कितने रंगीन हैं; ग्रिड के बाहर के खाने खाली माने जाते हैं। सिर्फ़ कोने से छूने वाले खाने नहीं गिने जाते। फिर उस खाली खाने को इस तालिका से रंग दीजिए (गिनती → रंग): 0 → 0, 1 → 4, 2 → 3, 3 → 7, 4 → 9।

सिर्फ़ आख़िरी ग्रिड दीजिए, यानी चरण 3 के बाद वाला।
```

### hood3 (`hood3-giant/1`)

**English**

```text
Apply the rule below 3 times in a row (rounds 1, 2 and 3). Round 1 works on the input grid, round 2 on the grid from round 1, and round 3 on the grid from round 2; in each round, "input grid" in the rule means the grid that round starts from.

The rule: The neighbours of a square are the 4 squares that touch it only at a corner (diagonally). Squares outside the grid count as empty. For every square, count how many of its neighbours are coloured (not 0) in the input grid.
- An empty square (0) becomes colour 3 if this count is one of: 2, 4.
- A coloured square keeps its colour if this count is one of: 0, 1.
- Every other square becomes 0.
All squares change at the same time: always count on the input grid, not on squares you have already changed.

Give only the final grid, after round 3.
```

**Hindi**

```text
नीचे दिया नियम लगातार 3 बार लागू कीजिए (दौर 1, 2 और 3)। दौर 1 इनपुट ग्रिड पर लागू होता है, दौर 2 दौर 1 से मिले ग्रिड पर, और दौर 3 दौर 2 से मिले ग्रिड पर; हर दौर में, नियम में लिखे "इनपुट ग्रिड" का मतलब वह ग्रिड है जिससे वह दौर शुरू होता है।

नियम: किसी खाने के पड़ोसी हैं: वे 4 खाने जो उसे सिर्फ़ कोने से छूते हैं (तिरछे)। ग्रिड के बाहर के खाने खाली माने जाते हैं। हर खाने के लिए, इनपुट ग्रिड में गिनिए कि उसके पड़ोसियों में से कितने रंगीन हैं (यानी 0 नहीं हैं)।
- खाली खाने (0) का रंग 3 हो जाता है, अगर यह गिनती इनमें से कोई एक हो: 2, 4।
- रंगीन खाना अपना रंग बनाए रखता है, अगर यह गिनती इनमें से कोई एक हो: 0, 1।
- बाकी हर खाना 0 हो जाता है।
सारे खाने एक साथ बदलते हैं: गिनती हमेशा इनपुट ग्रिड पर कीजिए, उन खानों पर नहीं जिन्हें आप पहले ही बदल चुके हैं।

सिर्फ़ आख़िरी ग्रिड दीजिए, यानी दौर 3 के बाद वाला।
```

### hood3 (`hood3-giant/3`)

**English**

```text
Apply the rule below 3 times in a row (rounds 1, 2 and 3). Round 1 works on the input grid, round 2 on the grid from round 1, and round 3 on the grid from round 2; in each round, "input grid" in the rule means the grid that round starts from.

The rule: The neighbours of a square are the 2 squares to its left and the 2 squares to its right, in the same row. Squares outside the grid count as empty. For every square, count how many of its neighbours are coloured (not 0) in the input grid.
- An empty square (0) becomes colour 9 if this count is one of: 2.
- A coloured square keeps its colour if this count is one of: 0, 1, 3.
- Every other square becomes 0.
All squares change at the same time: always count on the input grid, not on squares you have already changed.

Give only the final grid, after round 3.
```

**Hindi**

```text
नीचे दिया नियम लगातार 3 बार लागू कीजिए (दौर 1, 2 और 3)। दौर 1 इनपुट ग्रिड पर लागू होता है, दौर 2 दौर 1 से मिले ग्रिड पर, और दौर 3 दौर 2 से मिले ग्रिड पर; हर दौर में, नियम में लिखे "इनपुट ग्रिड" का मतलब वह ग्रिड है जिससे वह दौर शुरू होता है।

नियम: किसी खाने के पड़ोसी हैं: उसी पंक्ति में उसके बाईं ओर के 2 खाने और दाईं ओर के 2 खाने। ग्रिड के बाहर के खाने खाली माने जाते हैं। हर खाने के लिए, इनपुट ग्रिड में गिनिए कि उसके पड़ोसियों में से कितने रंगीन हैं (यानी 0 नहीं हैं)।
- खाली खाने (0) का रंग 9 हो जाता है, अगर यह गिनती इनमें से कोई एक हो: 2।
- रंगीन खाना अपना रंग बनाए रखता है, अगर यह गिनती इनमें से कोई एक हो: 0, 1, 3।
- बाकी हर खाना 0 हो जाता है।
सारे खाने एक साथ बदलते हैं: गिनती हमेशा इनपुट ग्रिड पर कीजिए, उन खानों पर नहीं जिन्हें आप पहले ही बदल चुके हैं।

सिर्फ़ आख़िरी ग्रिड दीजिए, यानी दौर 3 के बाद वाला।
```

### hood3 (`hood3-giant/7`)

**English**

```text
Apply the rule below 3 times in a row (rounds 1, 2 and 3). Round 1 works on the input grid, round 2 on the grid from round 1, and round 3 on the grid from round 2; in each round, "input grid" in the rule means the grid that round starts from.

The rule: The neighbours of a square are the 8 squares that touch it by a side or by a corner. Squares outside the grid count as empty. For every square, count how many of its neighbours are coloured (not 0) in the input grid.
- An empty square (0) becomes colour 5 if this count is one of: 2.
- A coloured square keeps its colour if this count is one of: 0, 4, 7.
- Every other square becomes 0.
All squares change at the same time: always count on the input grid, not on squares you have already changed.

Give only the final grid, after round 3.
```

**Hindi**

```text
नीचे दिया नियम लगातार 3 बार लागू कीजिए (दौर 1, 2 और 3)। दौर 1 इनपुट ग्रिड पर लागू होता है, दौर 2 दौर 1 से मिले ग्रिड पर, और दौर 3 दौर 2 से मिले ग्रिड पर; हर दौर में, नियम में लिखे "इनपुट ग्रिड" का मतलब वह ग्रिड है जिससे वह दौर शुरू होता है।

नियम: किसी खाने के पड़ोसी हैं: वे 8 खाने जो उसे किसी किनारे या किसी कोने से छूते हैं। ग्रिड के बाहर के खाने खाली माने जाते हैं। हर खाने के लिए, इनपुट ग्रिड में गिनिए कि उसके पड़ोसियों में से कितने रंगीन हैं (यानी 0 नहीं हैं)।
- खाली खाने (0) का रंग 5 हो जाता है, अगर यह गिनती इनमें से कोई एक हो: 2।
- रंगीन खाना अपना रंग बनाए रखता है, अगर यह गिनती इनमें से कोई एक हो: 0, 4, 7।
- बाकी हर खाना 0 हो जाता है।
सारे खाने एक साथ बदलते हैं: गिनती हमेशा इनपुट ग्रिड पर कीजिए, उन खानों पर नहीं जिन्हें आप पहले ही बदल चुके हैं।

सिर्फ़ आख़िरी ग्रिड दीजिए, यानी दौर 3 के बाद वाला।
```
