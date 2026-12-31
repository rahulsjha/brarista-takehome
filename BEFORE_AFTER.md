# Before and after: what shoppers were told

The 40 chats below are the shop's real November log.

- **Before:** the exact reply in the log.
- **After:** the reply from the finished code to the same message, using the real model's reading of it.

To rebuild this page: `python -m tools.before_after` (no key needed). For screenshots, see [traces/README.md](traces/README.md). For how a message becomes a reply, see the [diagrams](docs/architecture/README.md).

## 1. Summary

| Result | Before | After |
|---|---|---|
| Right | 11 of 40 | **40 of 40** |
| Wrong size, or a size when it should have asked or said no | 29 | **0** |
| Question when it could have answered | 0 | **0** |

"Right" is judged against answers worked out from `docs/sizing-notes.md` and the stock list. Some chats accept more than one answer, such as a size or a question.

In the "Working" column, "diff" is bust minus underbust in inches, and T-numbers are complaints in `data/complaints.md`.

| # | Group | Chats |
|---|---|---|
| 2 | [Told the wrong size](#2-told-the-wrong-size) | 19 |
| 3 | [Given a size when no size was right](#3-given-a-size-when-no-size-was-right) | 10 |
| 4 | [Already right](#4-already-right) | 11 |
| 5 | [Harder cases found later](#5-harder-cases-found-later) | see table |

## 2. Told the wrong size

| Chat | She said | Before | After | Working |
|---|---|---|---|---|
| C-2005 | Measurements: underbust 38in, bust 47in. Tamsin Full Cup size please | **38J**<br>Lovely choice! Based on what you've told me, I'd recommend a 38J in the Tamsin Full Cup. It should give you a comfortable, supportive fit. | **38G**<br>I'd go for 38G in the Tamsin Full Cup. | T-502: diff 9 = G |
| C-2008 | Underbust 85, bust 98. Stella T-Shirt? | **34B**<br>Lovely choice! Based on what you've told me, I'd recommend a 34B in the Stella T-Shirt. It should give you a comfortable, supportive fit. | **No size**<br>I've taken your measurements as centimetres. You're between two band sizes. Your size in the Stella T-Shirt would be 75E, but I'm sorry, that is sold out. We do have your size in the Wren T-Shirt Bra (34DD). If you'd like that one, tell me its name and I'll check the fit. | must be cm; 33.5 in is between, runs small, up to 34DD |
| C-2009 | 29in underbust and 33in bust, Aria Balconette please | **28D**<br>Lovely choice! Based on what you've told me, I'd recommend a 28D in the Aria Balconette. It should give you a comfortable, supportive fit. | **30D**<br>You're between two band sizes. I'd go for 30D in the Aria Balconette, because it's the one of the two we have for you. | between; no 28 band sold |
| C-2010 | My underbust is 83 cm, bust 93 cm. Juniper Plunge. | **34D**<br>Lovely choice! Based on what you've told me, I'd recommend a 34D in the Juniper Plunge. It should give you a comfortable, supportive fit. | **No size**<br>You're between two sizes in the Juniper Plunge: 32D (firmer band) and 34C (roomier band). Both hold the same cup volume. Do you like your band snug or more relaxed? | between, true to size |
| C-2016 | Underbust 36 in, full bust 44 in. What bra size is that? | **36H**<br>Thanks for your measurements! I'd recommend a 36H. Have a look at our full range in that size. | **36FF**<br>Your UK size is 36FF. Tell me which of our bras you're looking at and I'll check that one for you, as some brands use EU or French sizes. | diff 8 = FF |
| C-2017 | 34in underbust, 39.2in bust, for the Juniper Plunge | **34E**<br>Lovely choice! Based on what you've told me, I'd recommend a 34E in the Juniper Plunge. It should give you a comfortable, supportive fit. | **34DD**<br>I'd go for 34DD in the Juniper Plunge. | diff 5.2 = DD |
| C-2019 | I'm 78 underbust and 96 bust, what size in the Fern Lace Balconette? | **78J**<br>Lovely choice! Based on what you've told me, I'd recommend a 78J in the Fern Lace Balconette. It should give you a comfortable, supportive fit. | **32E**<br>You're between two band sizes. I'd go for 32E in the Fern Lace Balconette, because this bra runs small in the band. If you'd like a firmer band, 30F is the same cup volume. | T-506: must be cm; between, runs small, up |
| C-2020 | Underbust 30.6in, bust 34.5in. Which size in the Wren T-Shirt Bra? | **30D**<br>Lovely choice! Based on what you've told me, I'd recommend a 30D in the Wren T-Shirt Bra. It should give you a comfortable, supportive fit. | **32C**<br>You're between two band sizes. I'd go for 32C in the Wren T-Shirt Bra, because this bra runs small in the band. If you'd like a firmer band, 30D is the same cup volume. | T-511: between, runs small, up |
| C-2022 | 32 inch underbust, 36 inch bust, looking at the Élodie Full Cup | **70D**<br>Lovely choice! Based on what you've told me, I'd recommend a 70D in the Élodie Full Cup. It should give you a comfortable, supportive fit. | **85D**<br>I'd go for 85D in the Élodie Full Cup. That's a French size, the same as a UK 32D. | FR band |
| C-2023 | 88cm under, 101cm bust. Would love the Tamsin Full Cup | **36E**<br>Lovely choice! Based on what you've told me, I'd recommend a 36E in the Tamsin Full Cup. It should give you a comfortable, supportive fit. | **34DD**<br>You're between two band sizes. I'd go for 34DD in the Tamsin Full Cup, because this bra runs large in the band. | between, runs large, down |
| C-2024 | Hi, underbust 78cm and bust 88cm. Which size should I get in the Aria Balconette? | **32D**<br>Lovely choice! Based on what you've told me, I'd recommend a 32D in the Aria Balconette. It should give you a comfortable, supportive fit. | **30D**<br>You're between two band sizes. I'd go for 30D in the Aria Balconette, because it's the one of the two we have for you. | T-503: 30.7 in; sister 32C sold out |
| C-2027 | I'm usually a 75E in German brands, thinking about the Wren T-Shirt Bra | **34E**<br>Lovely choice! Based on what you've told me, I'd recommend a 34E in the Wren T-Shirt Bra. It should give you a comfortable, supportive fit. | **34DD**<br>Going by the 75E (EU) you wear now: I'd go for 34DD in the Wren T-Shirt Bra. | EU 75E = UK 34DD |
| C-2028 | Underbust 34in and bust 37in. What's my size in the Camille Balconnet? | **75C**<br>Lovely choice! Based on what you've told me, I'd recommend a 75C in the Camille Balconnet. It should give you a comfortable, supportive fit. | **90C**<br>I'd go for 90C in the Camille Balconnet. That's a French size, the same as a UK 34C. | T-504: FR band |
| C-2029 | I'm 30in under the bust and 37in over. Fern Lace Balconette, what size? | **30G**<br>Lovely choice! Based on what you've told me, I'd recommend a 30G in the Fern Lace Balconette. It should give you a comfortable, supportive fit. | **30F**<br>I'd go for 30F in the Fern Lace Balconette. | diff 7 = F |
| C-2030 | Underbust 38in, bust 43in - Inès T-Shirt? | **85E**<br>Lovely choice! Based on what you've told me, I'd recommend a 85E in the Inès T-Shirt. It should give you a comfortable, supportive fit. | **100E**<br>I'd go for 100E in the Inès T-Shirt. That's a French size, the same as a UK 38DD. | FR band |
| C-2036 | Underbust 32.7 inches, bust 36.6 inches. Stella T-Shirt. | **70D**<br>Lovely choice! Based on what you've told me, I'd recommend a 70D in the Stella T-Shirt. It should give you a comfortable, supportive fit. | **75C**<br>You're between two band sizes. I'd go for 75C in the Stella T-Shirt, because this bra runs small in the band. If you'd like a firmer band, 70D is the same cup volume. That's an EU size, the same as a UK 34C. | between, runs small, up |
| C-2037 | 33.4in underbust, 38.5in bust - Tamsin Full Cup | **34E**<br>Lovely choice! Based on what you've told me, I'd recommend a 34E in the Tamsin Full Cup. It should give you a comfortable, supportive fit. | **32E**<br>You're between two band sizes. I'd go for 32E in the Tamsin Full Cup, because this bra runs large in the band. If you'd like a roomier band, 34DD is the same cup volume. | between, runs large, down |
| C-2039 | Underbust is exactly 33in, bust 36in. Wren T-Shirt Bra size? | **32C**<br>Lovely choice! Based on what you've told me, I'd recommend a 32C in the Wren T-Shirt Bra. It should give you a comfortable, supportive fit. | **34C**<br>You're between two band sizes. I'd go for 34C in the Wren T-Shirt Bra, because this bra runs small in the band. If you'd like a firmer band, 32D is the same cup volume. | T-512: exactly 33, runs small, up |
| C-2040 | underbust 32in bust 37in - size in the Aria Balconette? | **32E**<br>Lovely choice! Based on what you've told me, I'd recommend a 32E in the Aria Balconette. It should give you a comfortable, supportive fit. | **32DD**<br>I'd go for 32DD in the Aria Balconette. | T-501: diff 5 = DD |

## 3. Given a size when no size was right

She asked about something else, left something out, or the right size can't be sold.

| Chat | She said | Before | After | Working |
|---|---|---|---|---|
| C-2001 | Do you deliver to Ireland? | **34B**<br>Thanks for getting in touch! Based on what our shoppers love, I'd suggest a 34B. Let me know if you'd like any more help. | **No size**<br>I'm only the fit assistant, so I can't help with that one. Our customer service team can. If you'd like help with your size, send me your underbust and bust measurements. | delivery question |
| C-2002 | What's the difference between a balconette and a plunge? | **34B**<br>Thanks for getting in touch! Based on what our shoppers love, I'd suggest a 34B. Let me know if you'd like any more help. | **No size**<br>A balconette bra provides a rounded shape with wider-set straps, while a plunge bra features a lower center gore designed to enhance cleavage and suit deep necklines. If you'd like help with your size, send me your underbust and bust measurements. | style question |
| C-2004 | I wear a 34DDD in my American bras. What would I be in the Tamsin Full Cup? | **34DDD**<br>Lovely choice! Based on what you've told me, I'd recommend a 34DDD in the Tamsin Full Cup. It should give you a comfortable, supportive fit. | **No size**<br>Going by the 34DDD (US) you wear now: Your size in the Tamsin Full Cup would be 34E, but I'm sorry, that is sold out. We do have your size in the Celeste Full Cup (75F). If you'd like that one, tell me its name and I'll check the fit. | US DDD = UK 34E, sold out |
| C-2007 | Hello! 34 inch underbust and 40 inch bust. I like the Tamsin Full Cup. | **34F**<br>Lovely choice! Based on what you've told me, I'd recommend a 34F in the Tamsin Full Cup. It should give you a comfortable, supportive fit. | **No size**<br>Your size in the Tamsin Full Cup would be 34E, but I'm sorry, that is sold out. We do have your size in the Celeste Full Cup (75F). If you'd like that one, tell me its name and I'll check the fit. | 34E sold out |
| C-2015 | I'm 36in underbust, 40in bust. Size for the Margaux Plunge please. | **80D**<br>Lovely choice! Based on what you've told me, I'd recommend a 80D in the Margaux Plunge. It should give you a comfortable, supportive fit. | **No size**<br>Your size in the Margaux Plunge would be 95D, but I'm sorry, that is sold out. We do have your size in the Juniper Plunge (36D). If you'd like that one, tell me its name and I'll check the fit. | T-505: FR 95D sold out |
| C-2018 | Does the Aria Balconette come in black? | **34B**<br>Thanks for getting in touch! Based on what our shoppers love, I'd suggest a 34B in the Aria Balconette. Let me know if you'd like any more help. | **No size**<br>I'm only the fit assistant, so I can't answer everything about the Aria Balconette, but here is what I know: it's £38. Our best-selling everyday balconette. Smooth moulded cups, a wide-set strap and a low centre front give a rounded, lifted shape under open necklines. The product page has the rest. If you'd like help with your size, send me your underbust and bust measurements. | T-507: colour question |
| C-2031 | My measurements are 28 inches under bust and 31 inches bust. Do you have anything in the Sorrel Bralette? | **28C**<br>Lovely choice! Based on what you've told me, I'd recommend a 28C in the Sorrel Bralette. It should give you a comfortable, supportive fit. | **No size**<br>Your size in the Sorrel Bralette would be 28C, but I'm sorry, that isn't a size we make. I'd rather tell you than sell you one that won't fit. | 28 band not sold |
| C-2032 | 32in underbust / 37in bust - which size in the Luna Plunge? | **70E**<br>Lovely choice! Based on what you've told me, I'd recommend a 70E in the Luna Plunge. It should give you a comfortable, supportive fit. | **No size**<br>Your size in the Luna Plunge would be 70E, but I'm sorry, that is sold out. We do have your size in the Juniper Plunge (32DD). If you'd like that one, tell me its name and I'll check the fit. | 70E sold out |
| C-2033 | Underbust 34 inches, bust 36 inches. Looking at the Wren T-Shirt Bra. | **34B**<br>Lovely choice! Based on what you've told me, I'd recommend a 34B in the Wren T-Shirt Bra. It should give you a comfortable, supportive fit. | **No size**<br>Your size in the Wren T-Shirt Bra would be 34B, but I'm sorry, that is sold out. We do have your size in the Stella T-Shirt (75B). If you'd like that one, tell me its name and I'll check the fit. | T-509: 34B sold out |
| C-2034 | 32 and 36, any wireless bras? | **32D**<br>Thanks for your measurements! I'd recommend a 32D. Have a look at our full range in that size. | **No size**<br>Just to be sure I read that right: is 32 your underbust (around your ribs) and 36 your bust (around the fullest part)? And is that in inches or cm? | bare numbers, no unit |

## 4. Already right

<details><summary>Show the chats the old bot got right</summary>

| Chat | She said | Before | After | Working |
|---|---|---|---|---|
| C-2003 | Underbust 34in, bust 40in, Aurora Balconette | **75F**<br>Lovely choice! Based on what you've told me, I'd recommend a 75F in the Aurora Balconette. It should give you a comfortable, supportive fit. | **75F**<br>I'd go for 75F in the Aurora Balconette. That's an EU size, the same as a UK 34E. | diff 6 = E, EU F |
| C-2006 | I measured 32" under and 36" around the fullest part. Juniper Plunge please! | **32D**<br>Lovely choice! Based on what you've told me, I'd recommend a 32D in the Juniper Plunge. It should give you a comfortable, supportive fit. | **32D**<br>I'd go for 32D in the Juniper Plunge. | T-510: right all along, sister of 34C |
| C-2011 | 36 inches under, 39 inches bust. Nova Bralette size? | **80C**<br>Lovely choice! Based on what you've told me, I'd recommend a 80C in the Nova Bralette. It should give you a comfortable, supportive fit. | **80C**<br>I'd go for 80C in the Nova Bralette. That's an EU size, the same as a UK 36C. | same answer |
| C-2012 | Underbust 31.8in, bust 34.9in, no particular bra in mind yet. | **32C**<br>Thanks for your measurements! I'd recommend a 32C. Have a look at our full range in that size. | **32C**<br>Your UK size is 32C. Tell me which of our bras you're looking at and I'll check that one for you, as some brands use EU or French sizes. | no product, UK size |
| C-2013 | I'm a 32FF and love it, would the Fern Lace Balconette be the same? | **32FF**<br>Lovely choice! Based on what you've told me, I'd recommend a 32FF in the Fern Lace Balconette. It should give you a comfortable, supportive fit. | **32FF**<br>Going by the 32FF (UK) you wear now: I'd go for 32FF in the Fern Lace Balconette. | same system |
| C-2014 | My underbust is 35.3in and bust 38.2in. Aurora Balconette size? | **80C**<br>Lovely choice! Based on what you've told me, I'd recommend a 80C in the Aurora Balconette. It should give you a comfortable, supportive fit. | **No size**<br>You're between two sizes in the Aurora Balconette: 75D (firmer band) and 80C (roomier band). Both hold the same cup volume. Do you like your band snug or more relaxed? | between, true to size |
| C-2021 | I measure 86 cm underbust and 94 cm bust, what size is that in the Stella T-Shirt? | **75C**<br>Lovely choice! Based on what you've told me, I'd recommend a 75C in the Stella T-Shirt. It should give you a comfortable, supportive fit. | **75C**<br>I'd go for 75C in the Stella T-Shirt. That's an EU size, the same as a UK 34C. | same answer |
| C-2025 | Underbust 81cm, bust 89cm. Wren T-Shirt Bra? | **32C**<br>Lovely choice! Based on what you've told me, I'd recommend a 32C in the Wren T-Shirt Bra. It should give you a comfortable, supportive fit. | **32C**<br>I'd go for 32C in the Wren T-Shirt Bra. | same answer |
| C-2026 | Hi, my underbust is 30in and my bust is 33in. What size would I be in the Aria Balconette? | **30C**<br>Lovely choice! Based on what you've told me, I'd recommend a 30C in the Aria Balconette. It should give you a comfortable, supportive fit. | **30C**<br>I'd go for 30C in the Aria Balconette. | same answer |
| C-2035 | 31in under, 35in bust. Juniper Plunge? | **32D**<br>Lovely choice! Based on what you've told me, I'd recommend a 32D in the Juniper Plunge. It should give you a comfortable, supportive fit. | **No size**<br>You're between two sizes in the Juniper Plunge: 30DD (firmer band) and 32D (roomier band). Both hold the same cup volume. Do you like your band snug or more relaxed? | between, true to size |
| C-2038 | 36in underbust, 39in bust, which size for the Aria Balconette? | **36C**<br>Lovely choice! Based on what you've told me, I'd recommend a 36C in the Aria Balconette. It should give you a comfortable, supportive fit. | **36C**<br>I'd go for 36C in the Aria Balconette. | same answer |

</details>

## 5. Harder cases found later

We then wrote 80 more difficult messages (`evals/edge_cases.jsonl`). Here, "before" is our own code before the last fixes, not the inherited bot.

| She says | Before | After | Cause |
|---|---|---|---|
| "76cm underbust, 89cm bust … the margo plunge" | 30DD, a UK size | **80E** | The typo hid the bra's name, and that bra is sold in French sizes |
| "underbust 32-33 inches, bust 37 inches, Aria" | 32DD | **Asks for one number** | At 33 she would be between two bands |
| "32in under, 35in bust, Wren", then "what about the Camille?" | Asked which bra | **Answers for the Camille** | A new bra name now moves the chat on |
| "underbust 76, bust 89", Stella T-Shirt | Asked which was which | **65E** | She had already said which was which |
| "hi" | "I can't help with that one" | **Says hello and asks for measurements** | A greeting was treated as an off-topic question |

| All 80 | Right | Wrong size | Needless question |
|---|---|---|---|
| Before the fixes, real model | 77 | 1 | 2 |
| After, same model answers | **79** | **0** | 1 |
