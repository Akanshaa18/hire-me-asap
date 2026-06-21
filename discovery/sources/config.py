ROLE_SYNONYMS = [
    "data scientist",
    "machine learning engineer",
    "applied scientist",
    "data analyst",
    "analytics engineer",
    "business intelligence analyst",
    "research scientist"
]

EXCLUDE_LEVELS = ["director", "head of", "vp", "vice president",
                  "principal", "staff", "distinguished", "chief"]

MIN_BASE = 130000
MAX_BASE = 210000

def is_target_title(title: str) -> bool:
    t = title.lower()
    if any(bad in t for bad in EXCLUDE_LEVELS):
        return False
    # keep if it matches any synonym
    return any(role in t for role in ROLE_SYNONYMS)