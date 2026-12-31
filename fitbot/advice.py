"""Decides what to tell the shopper: a size we can sell her, or one clear question.

`advise()` takes what the model read from her message. From there on it is only rules, so the same
facts always give the same answer and every branch can be tested without a model.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass

from . import sizing
from .catalogue import Catalogue

# What a tape measure can plausibly read. The two ranges don't overlap for an underbust, so the
# number itself tells us the unit when she leaves it out.
UNDERBUST_IN = (22, 50)
BUST_IN = (22, 65)

HOW_TO_MEASURE = (
    "Measure snugly around your ribs just under the bust, then around the fullest part, "
    "and tell me both numbers and whether they're in inches or cm."
)


@dataclass
class Advice:
    size: str | None
    reply: str
    reason: str  # short label for the log and the evals
    product: dict | None = None


def advise(facts: dict, message: str, catalogue: Catalogue, latest: str | None = None) -> Advice:
    """`message` is everything she has said in this chat, `latest` only the last thing."""
    latest = message if latest is None else latest
    read = [p for i in facts.get("product_ids") or [] if isinstance(i, str) and (p := catalogue.get(i))]
    products = [p for p in read if catalogue.mentioned(p, message)]
    if len(products) > 1:  # "what about the Camille?" moves on from the bra we were talking about
        products = [p for p in products if catalogue.mentioned(p, latest)] or products
    product = products[0] if len(products) == 1 else None
    # "85C, size in the Maison Verre Camille?" names the bra she wants, not the country of her 85C.
    about_her = re.sub(re.escape(product["brand"]), "", message, flags=re.IGNORECASE) if product else message
    system = str(facts.get("current_size_system") or "").upper() or None
    named = _names_system(system, about_her)
    if system:
        facts = {**facts, "current_size_system": system if named else None, "doubted_system": None if named else system}

    def ask(reason: str, reply: str) -> Advice:
        return Advice(None, reply, reason, product)

    if not facts:
        return ask("unreadable", f"Sorry, I didn't catch that. {HOW_TO_MEASURE}")
    if facts.get("wants_size") is False:
        return ask("not_a_size_question", _answer(facts, latest, product))
    if len(products) > 1:
        names = " or the ".join(p["name"] for p in products)
        return ask("several_products", f"Happy to help with each of those. They can fit differently, so which shall we start with: the {names}?")
    if facts.get("other_product") and not product:
        return ask(
            "unknown_product",
            f"I can't find \"{facts['other_product']}\" in our shop, so I don't want to guess how it fits. "
            "Which of our bras are you looking at? The name is at the top of the product page.",
        )

    if read and not products and (style := read[0]["name"].split(maxsplit=1)[-1]).lower() in message.lower():
        # A name we can't match, but she does have one bra in mind: its size may not be a UK one.
        return ask("unsure_which_product", f"Do you mean the {read[0]['name']}? Tell me the {style} you're looking at, by the name on its page, and I'll find your size in it.")

    underbust, bust = _number(facts.get("underbust")), _number(facts.get("bust"))
    if underbust and bust:
        return _from_measurements(facts, message, underbust, bust, product, catalogue, ask)
    if facts.get("current_size") and not (underbust or bust):  # one measurement might disagree with it, so finish measuring
        two = _TWO_SIZES.search(message)
        if two and not _ONE_SIZE.search(message[two.end():]):
            return ask("two_current_sizes", f"You mentioned {two[0]}, and those fit differently. Which one fits you best? If you're not sure, your underbust and bust measurements work too.")
        return _from_current_size(facts, product, catalogue, ask)
    if underbust or bust:
        have, need = ("underbust", "bust, around the fullest part") if underbust else ("bust", "underbust, snugly around your ribs just under the bust")
        return ask("one_measurement", f"Thanks, I have your {have}. To get your size right I also need your {need}. What does the tape say?")
    where = f" in the {product['name']}" if product else ""
    return ask("nothing_to_go_on", f"I'd love to find your size{where}. {HOW_TO_MEASURE} If you already have a bra that fits well, its size and country (UK, US, EU or French) works too.")


# -- from a tape measure ----------------------------------------------------
def _from_measurements(facts, message, underbust, bust, product, catalogue, ask) -> Advice:
    units = facts.get("underbust_unit"), facts.get("bust_unit")
    if facts.get("labelled") is False and not any(units) and not _says_underbust(underbust, message):
        return ask(
            "unlabelled_numbers",
            f"Just to be sure I read that right: is {underbust:g} your underbust (around your ribs) "
            f"and {bust:g} your bust (around the fullest part)? And is that in inches or cm?",
        )
    if spread := _range_around((underbust, bust), message):
        return ask("a_range", f"You gave me a range, {spread}, and that can change your size. Could you measure once more, with the tape level, and tell me the one number you get?")
    under_in, under_unit = _to_inches(underbust, units[0] or units[1], UNDERBUST_IN)
    bust_in, bust_unit = _to_inches(bust, units[1] or units[0], BUST_IN)
    if under_in is None or bust_in is None:
        return ask("implausible", f"Those numbers don't look quite right to me ({underbust:g} and {bust:g}). Could you measure again? {HOW_TO_MEASURE}")
    if bust_in < under_in:
        return ask("bust_below_underbust", "Your bust came out smaller than your underbust, so I think the two may be swapped. Which number is around your ribs, and which is around the fullest part?")

    try:
        fit = sizing.fit_for(under_in, bust_in)
    except sizing.NoSuchSize:
        return ask("off_the_chart", f"Those measurements fall outside our size chart, so I'd rather check than guess. Could you measure once more? {HOW_TO_MEASURE}")

    note = ""
    if not any(units):
        words = {"in": "inches", "cm": "centimetres"}
        note = f"I've taken your measurements as {words[under_unit]}. "
        if under_unit != bust_unit:
            note = f"I've read your underbust as {underbust:g} {words[under_unit]} and your bust as {bust:g} {words[bust_unit]}. "

    if fit.between:
        return _between(facts, fit, product, catalogue, note, ask)
    return _offer(fit.nearest, product, catalogue, ask, note, worn=_worn_uk(facts))


def _between(facts, fit: sizing.Fit, product, catalogue, note, ask) -> Advice:
    """Two sister sizes could work. Pick only when something tells us which."""
    down, up = fit.smaller_band, fit.larger_band
    pref = {"snug": down, "relaxed": up}.get(facts.get("band_preference"))
    lean = {"Runs small in the band": up, "Runs large in the band": down}.get(product["fit_note"]) if product else None

    # She likes it one way and the bra is cut the other: our orders can't tell us who wins, so ask.
    conflict = bool(pref and lean and pref != lean)
    pick = None if conflict else pref or lean
    why = ""
    if pick and lean == pick:
        why = f"this bra {product['fit_note'].lower()}"
    elif pick:
        why = "you like a snug band" if pick == down else "you like a more relaxed band"
    elif product:
        worn = _worn_uk(facts)
        if not conflict and worn in (down, up) and facts.get("current_size_fits") is not False:
            pick, why = worn, "that matches the size you already wear"
        else:
            # Either band can work, so if we can only sell her one of them, that's the one.
            sellable = [s for s in (down, up) if _status(s, product, catalogue)[1] == "ok"]
            if len(sellable) == 1:
                pick, why = sellable[0], "it's the one of the two we have for you"

    if pick:
        other = up if pick == down else down
        return _offer(pick, product, catalogue, ask, note + "You're between two band sizes. ", because=why, other=other)

    names = [_status(s, product, catalogue) for s in (down, up)]
    if product and all(status != "ok" for _, status in names):
        return _offer(fit.nearest, product, catalogue, ask, note + "You're between two band sizes. ")
    if not (names[0][0] and names[1][0]):
        return ask("off_the_chart", "You're right at the edge of our size range, so I'd rather check than guess. " + HOW_TO_MEASURE)
    if not product:
        real = [size for size in (down, up) if sizing.parse_size(size)[0] in sizing.BANDS["UK"]]
        if len(real) == 1:  # the edge of the chart: the other band doesn't exist
            return ask("between", f"{note}Your closest UK size is {real[0]}. Which of our bras are you looking at? I'll check that one for you.")
        return ask("between", f"{note}You're between two UK sizes: {names[0][0]} (firmer band) and {names[1][0]} (roomier band). Both hold the same cup volume. Which of our bras are you looking at? Some run small, and that decides it.")
    if conflict:  # she has told us what she likes, so don't ask it again
        usual, liked = (names[1][0], names[0][0]) if lean == up else (names[0][0], names[1][0])
        cut, feel = ("small", "very firm") if lean == up else ("large", "very loose")
        return ask("between", f"{note}You're between two sizes, and this bra already runs {cut} in the band. {usual} is the usual choice in the {product['name']}. {liked} is the same cup volume, but its band could feel {feel}.")
    return ask("between", f"{note}You're between two sizes in the {product['name']}: {names[0][0]} (firmer band) and {names[1][0]} (roomier band). Both hold the same cup volume. Do you like your band snug or more relaxed?")


# -- from the size she wears now --------------------------------------------
# The model sometimes fills in a country she never mentioned, and a wrong one moves her three sizes.
# So a system only counts if a word for it is in the message. If the model says US and we find no
# word for it, a size that UK and US shops read differently (34G) gets a question.
_SYSTEM_WORDS = {
    # "us" is also a word ("can you tell us"), so in small letters it needs a size next to it
    "US": r"\b((?-i:US)|usa|u\.s\.?|america\w*|canad\w*|the states|victoria'?s secret|us(?= (siz|bra|\d))|(?<=\bin )us)(?!\w)|\d\s?[a-k]{1,3} \(?us\b",
    "EU": r"\b(eu|euro\w*|german\w*|ital\w*|dutch|netherlands|pol(ish|and)|swed\w+|dan(ish|mark)|austria\w*|lunetta)\b",
    "FR": r"\b(fr|french|france|spa(in|nish)|belgi\w+|maison)\b",
}


_ONE_SIZE = re.compile(r"\b\d{2,3}\s?[A-K]{1,3}\b", re.IGNORECASE)
# "34C or 34D", "34C/D"
_TWO_SIZES = re.compile(r"\b\d{2,3}\s?[A-K]{1,3}\s*(?:(?:or|to|and|-|–|/)\s*(?:an? )?\d{2,3}\s?|/\s*)[A-K]{1,3}\b", re.IGNORECASE)


def _names_system(system, message: str) -> bool:
    return system not in _SYSTEM_WORDS or bool(re.search(_SYSTEM_WORDS[system], message, re.IGNORECASE))


def _system_of(facts) -> str | None:
    """Which country's size is it? None when it could be more than one."""
    stated = facts.get("current_size_system")
    if stated in sizing.BANDS:
        return stated
    if stated:  # a country we have no table for
        return None
    try:
        band, cup = sizing.parse_size(str(facts.get("current_size")).replace(" ", ""))
    except sizing.NoSuchSize:
        return None
    if band < 50:
        if cup in sizing.UK_CUPS:
            differs = cup in sizing.CUPS["US"] and sizing.to_uk(f"{band}{cup}", "US") != f"{band}{cup}"
            return None if differs and facts.get("doubted_system") == "US" else "UK"  # we are a UK shop
        return "US" if cup == "DDD" else None
    if band < 75:
        return "EU"
    return "FR" if band > 90 else None


def _worn_uk(facts) -> str | None:
    system = _system_of(facts)
    try:
        return sizing.to_uk(str(facts.get("current_size")).replace(" ", ""), system) if system else None
    except sizing.NoSuchSize:
        return None


def _from_current_size(facts, product, catalogue, ask) -> Advice:
    worn = facts["current_size"]
    if facts.get("current_size_fits") is False:
        return ask("current_size_does_not_fit", f"If your {worn} isn't fitting well, I don't want to send you the same again. {HOW_TO_MEASURE}")
    uk = _worn_uk(facts)
    if not uk:
        return ask("unclear_current_size", f"Sizes differ by country, so I want to be sure about your {worn}. Is that a UK, US, EU or French size? If you're not sure, your underbust and bust measurements work too.")
    system = _system_of(facts)
    if not product:
        return ask("which_product", f"Thanks, I have you as a {worn} ({system}). Which of our bras are you looking at? Our brands use different size systems, so I'll convert it for you.")
    return _offer(uk, product, catalogue, ask, f"Going by the {worn} ({system}) you wear now: ")


# -- can we sell it? --------------------------------------------------------
def _status(uk_size, product, catalogue) -> tuple[str | None, str]:
    """(the size as this product labels it, 'ok' | 'sold_out' | 'not_made')."""
    if not uk_size:
        return None, "not_made"
    if product:
        try:
            label = sizing.to_system(uk_size, product["size_system"])
        except sizing.NoSuchSize:
            return None, "not_made"
        if label not in product["stock"]:
            return label, "not_made"
        return label, "ok" if product["stock"][label] > 0 else "sold_out"
    anywhere = any(_status(uk_size, p, catalogue)[1] == "ok" for p in catalogue.products)
    return uk_size, "ok" if anywhere else "not_made"


def _offer(uk_size, product, catalogue, ask, intro="", because="", other=None, worn=None) -> Advice:
    label, status = _status(uk_size, product, catalogue)
    if status != "ok":
        return ask(status, _cannot_sell(uk_size, label, status, product, catalogue, intro))
    if not product:
        return Advice(label, f"{intro}Your UK size is {label}. Tell me which of our bras you're looking at and I'll check that one for you, as some brands use EU or French sizes.", "size", None)

    reply = f"{intro}I'd go for {label} in the {product['name']}"
    reply += f", because {because}." if because else "."
    if other:
        other_label, other_status = _status(other, product, catalogue)
        if other_status == "ok":
            feel = "roomier" if sizing.parse_size(other)[0] > sizing.parse_size(uk_size)[0] else "firmer"
            reply += f" If you'd like a {feel} band, {other_label} is the same cup volume."
    elif worn and worn != uk_size and worn in sizing.sister_sizes(uk_size).values():
        reply += f" It holds the same cup volume as the UK {worn} you wear now, on the band that matches your measurements."
    if product["size_system"] != "UK":
        system = {"EU": "an EU", "FR": "a French"}[product["size_system"]]
        reply += f" That's {system} size, the same as a UK {uk_size}."
    return Advice(label, reply, "size", product)


def _cannot_sell(uk_size, label, status, product, catalogue, intro) -> str:
    if not product:
        return f"{intro}Your measurements come out at a UK {uk_size}, and I'm sorry, we don't have that size at the moment. I'd rather tell you than sell you one that won't fit."
    name = product["name"]
    shown = label or f"UK {uk_size}"
    problem = "is sold out" if status == "sold_out" else "isn't a size we make"
    reply = f"{intro}Your size in the {name} would be {shown}, but I'm sorry, that {problem}."
    same_style_first = sorted(catalogue.products, key=lambda p: p["style"] != product["style"])
    for alternative in same_style_first:
        alt_label, alt_status = _status(uk_size, alternative, catalogue)
        if alternative is not product and alt_status == "ok":
            return f"{reply} We do have your size in the {alternative['name']} ({alt_label}). If you'd like that one, tell me its name and I'll check the fit."
    return reply + " I'd rather tell you than sell you one that won't fit."


# -- not about size ---------------------------------------------------------
_LETTERS = re.compile(r"[^\W\d_]+")


def _answer(facts, latest, product) -> str:
    offer = " If you'd like help with your size, send me your underbust and bust measurements."
    if product:
        return (
            f"I'm only the fit assistant, so I can't answer everything about the {product['name']}, but here is what I know: "
            f"it's £{product['price_gbp']}. {product['description']} The product page has the rest.{offer}"
        )
    answer = facts.get("answer")
    if isinstance(answer, str) and answer.strip() and not re.search(r"\b\d{2,3}\s?[A-K]{1,3}\b", answer):
        return answer.strip() + offer
    if len(_LETTERS.findall(latest)) <= 2 and "?" not in latest:  # "hi", "hello there"
        return f"Hello! I can help you find your bra size. Which bra are you looking at? {HOW_TO_MEASURE}"
    return "I'm only the fit assistant, so I can't help with that one. Our customer service team can." + offer


# -- small helpers ----------------------------------------------------------
def _number(value) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if 0 < number < 1000 else None


def _says_underbust(underbust: float, message: str) -> bool:
    """'underbust 76, bust 89' says which is which, even when the model reports that it doesn't."""
    return bool(re.search(rf"\bunder\s?-?bust\s*(?:is|=|:)?\s*{underbust:g}(?![\d.])", message, re.IGNORECASE))


def _range_around(used: tuple, message: str) -> str | None:
    """'32-33 inches': the model reports one end of it, so look for the range in her own words."""
    number, unit = r"(\d+(?:\.\d+)?)", r"\s*(?:inches|inch|in|cms|cm|\")?\s*"
    for match in re.finditer(rf"(?<![\d.]){number}{unit}(-|–|/|to|or|and)\s*{number}(?![\d.])", message, re.IGNORECASE):
        low, high = float(match[1]), float(match[3])
        is_range = match[2].lower() in ("-", "–", "to")  # "32 and 36" is more likely her two measurements
        close = 0 < high - low <= (math.inf if is_range else 3 if high < 56 else 8)  # 56 and up can only be centimetres
        if {low, high} == set(used) or not close or not any(low <= n <= high for n in used):
            continue  # "32/34" can be her underbust and her bust
        settled = re.findall(rf"(?<![\d.]){number}(?![\d.]|\s?(?:AA|[A-K]{{1,3}})\b)", message[match.end():])
        if not any(low <= float(n) <= high for n in settled):  # "it's 32" answers the question
            return match[0]
    return None


def _to_inches(value: float, unit: str | None, plausible: tuple) -> tuple[float | None, str | None]:
    low, high = plausible
    for candidate, inches in (("in", value), ("cm", sizing.cm_to_in(value))):
        if unit in (None, candidate) and low <= inches <= high:
            return inches, candidate
    return None, None
