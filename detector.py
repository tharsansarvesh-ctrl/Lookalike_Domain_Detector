"""Heuristic lookalike-domain detection. This is a defensive screening aid, not proof."""
import json
import re
from pathlib import Path
from urllib.parse import urlparse
from difflib import SequenceMatcher

BRANDS_PATH = Path(__file__).parent / "brands.json"

# A deliberately small, transparent subset of common Greek/Cyrillic lookalikes.
HOMOGLYPHS = str.maketrans({
    "а": "a", "ɑ": "a", "α": "a",
    "е": "e", "ё": "e", "ε": "e",
    "о": "o", "ο": "o",
    "р": "p", "ρ": "p",
    "с": "c", "ϲ": "c",
    "х": "x", "χ": "x",
    "у": "y", "ү": "y",
    "і": "i", "ι": "i", "ӏ": "l",
    "ј": "j", "ѕ": "s",
    "м": "m", "т": "t", "к": "k", "в": "b", "н": "h",
})

def load_brands():
    with BRANDS_PATH.open(encoding="utf-8") as f:
        return json.load(f)

def normalize_domain(value):
    value = (value or "").strip()
    if not value:
        raise ValueError("Enter a domain name, for example: paypaI.com")
    if "://" not in value:
        value = "http://" + value
    parsed = urlparse(value)
    host = (parsed.hostname or "").strip(".").lower()
    if not host or " " in host or len(host) > 253:
        raise ValueError("That does not look like a valid domain name.")
    try:
        ascii_host = host.encode("idna").decode("ascii").lower()
        unicode_host = ascii_host.encode("ascii").decode("idna")
    except UnicodeError:
        raise ValueError("The domain contains invalid international characters.")
    if not re.fullmatch(r"[a-z0-9.-]+", ascii_host):
        raise ValueError("Please enter a valid domain name.")
    if "." not in ascii_host or any(not part or len(part) > 63 for part in ascii_host.split(".")):
        raise ValueError("Enter a fully qualified domain, such as example.com.")
    return ascii_host, unicode_host

def levenshtein(a, b):
    """Calculate edit distance using a memory-efficient dynamic-programming row."""
    if len(a) < len(b):
        a, b = b, a
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(
                current[-1] + 1,
                previous[j] + 1,
                previous[j - 1] + (ca != cb)
            ))
        previous = current
    return previous[-1]

def analyze_domain(value):
    ascii_host, unicode_host = normalize_domain(value)
    # Compare the second-level label, while preserving the full host in the result.
    labels = ascii_host.split(".")
    candidate = labels[-2] if len(labels) >= 2 else labels[0]
    brands = load_brands()
    findings = []

    for brand in brands:
        name = brand.lower().replace(" ", "")
        distance = levenshtein(candidate, name)
        similarity = round(SequenceMatcher(None, candidate, name).ratio() * 100)
        mapped = unicode_host.translate(HOMOGLYPHS).lower()
        mapped_label = mapped.split(".")[-2] if len(mapped.split(".")) >= 2 else mapped
        homoglyph = mapped_label == name and candidate != name
        subdomain_brand = any(part == name for part in labels[:-1])
        exact = candidate == name

        if exact or distance <= max(1, len(name) // 4) or homoglyph or subdomain_brand:
            reasons = []
            if exact:
                reasons.append("Exact brand-name match in the domain label")
            elif distance:
                reasons.append(f"Typo similarity: {distance} edit(s) from “{brand}”")
            if homoglyph:
                reasons.append("Possible Unicode homoglyph substitution")
            if subdomain_brand:
                reasons.append("Brand name appears in a subdomain")
            findings.append({
                "brand": brand,
                "distance": distance,
                "similarity": similarity,
                "homoglyph": homoglyph,
                "exact": exact,
                "reasons": reasons,
            })

    findings.sort(key=lambda item: (not item["homoglyph"], item["distance"], -item["similarity"]))
    # Rule-based indicator for prioritization only; it is not a probability.
    risk_score = 0
    if findings:
        best = findings[0]
        risk_score = 35 if best["exact"] else 25
        if best["similarity"] >= 85: risk_score += 25
        if best["homoglyph"]: risk_score += 30
        if any("subdomain" in reason.lower() for reason in best["reasons"]): risk_score += 15
        risk_score = min(risk_score, 100)
    risk_level = "High" if risk_score >= 70 else "Medium" if risk_score >= 40 else "Low" if risk_score else "No match"
    return {
        "domain": ascii_host, "unicode_domain": unicode_host,
        "findings": findings[:8], "status": "suspicious" if findings else "no_match",
        "risk_score": risk_score, "risk_level": risk_level,
    }
