"""
20-question QA benchmark over the synthetic Flipkart catalog.
Ground truth is derived deterministically from catalog.py data.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List

@dataclass
class BenchmarkQuestion:
    qid: str
    question: str
    category: str          # simple_lookup | filtering | comparison | multi_hop
    ground_truth: str
    key_terms: List[str]   # keywords that must appear in a correct answer
    difficulty: str        # easy | medium | hard

    def to_dict(self) -> dict:
        return {
            "qid": self.qid,
            "question": self.question,
            "category": self.category,
            "ground_truth": self.ground_truth,
            "key_terms": self.key_terms,
            "difficulty": self.difficulty,
        }


BENCHMARK: List[BenchmarkQuestion] = [

    # ── SIMPLE LOOKUP (5) ────────────────────────────────────────────────────
    BenchmarkQuestion(
        "Q01", "What is the price of the Sony WH-1000XM5 headphones?",
        "simple_lookup",
        "The Sony WH-1000XM5 headphones are priced at ₹29,990.",
        ["29990", "29,990"],
        "easy"
    ),
    BenchmarkQuestion(
        "Q02", "How much RAM does the ASUS ROG Strix G15 have?",
        "simple_lookup",
        "The ASUS ROG Strix G15 has 16GB DDR4 3200MHz RAM.",
        ["16GB", "16 GB"],
        "easy"
    ),
    BenchmarkQuestion(
        "Q03", "What is the battery capacity of the Redmi Note 13 Pro?",
        "simple_lookup",
        "The Redmi Note 13 Pro has a 5100mAh battery with 67W Turbo Charging.",
        ["5100", "5100mAh"],
        "easy"
    ),
    BenchmarkQuestion(
        "Q04", "Which GPU does the Acer Nitro 5 have?",
        "simple_lookup",
        "The Acer Nitro 5 is equipped with the NVIDIA RTX 3060 6GB GDDR6 GPU.",
        ["RTX 3060", "3060"],
        "easy"
    ),
    BenchmarkQuestion(
        "Q05", "What storage does the Samsung Galaxy Tab S8 have?",
        "simple_lookup",
        "The Samsung Galaxy Tab S8 has 128GB UFS 3.1 storage.",
        ["128GB", "128 GB"],
        "easy"
    ),

    # ── FILTERING (5) ────────────────────────────────────────────────────────
    BenchmarkQuestion(
        "Q06",
        "List all gaming laptops under ₹80,000 that have a dedicated GPU.",
        "filtering",
        "Three gaming laptops under ₹80,000 with dedicated GPUs: "
        "(1) Lenovo IdeaPad Gaming 3 at ₹72,990 with RTX 3050, "
        "(2) MSI Thin GF63 at ₹68,990 with GTX 1650, "
        "(3) Acer Nitro 5 at ₹79,999 with RTX 3060.",
        ["Lenovo IdeaPad Gaming", "MSI Thin GF63", "Acer Nitro 5"],
        "medium"
    ),
    BenchmarkQuestion(
        "Q07",
        "Which smartphones in the catalog are available under ₹20,000?",
        "filtering",
        "Three smartphones are available under ₹20,000: "
        "Samsung Galaxy M14 5G at ₹13,999, Redmi Note 13 Pro at ₹17,999, "
        "and OnePlus Nord CE 3 Lite at ₹19,999.",
        ["Samsung Galaxy M14", "Redmi Note 13 Pro", "OnePlus Nord CE 3 Lite"],
        "medium"
    ),
    BenchmarkQuestion(
        "Q08",
        "List all Smart TVs in the catalog.",
        "filtering",
        "Five Smart TVs: Samsung Crystal 4K 55\" (₹52,990), LG OLED C3 55\" (₹1,39,990), "
        "Sony Bravia X75L 55\" (₹74,990), Mi TV 5X 55\" (₹39,999), "
        "OnePlus TV Y1S Pro 55\" (₹34,999).",
        ["Samsung Crystal", "LG OLED C3", "Sony Bravia", "Mi TV", "OnePlus TV"],
        "medium"
    ),
    BenchmarkQuestion(
        "Q09",
        "Which headphones have Active Noise Cancellation (ANC) and cost less than ₹35,000?",
        "filtering",
        "Three ANC headphones under ₹35,000: JBL Tune 760NC at ₹6,999, "
        "Sony WH-1000XM5 at ₹29,990, and Bose QuietComfort 45 at ₹32,999.",
        ["JBL Tune 760NC", "Sony WH-1000XM5", "Bose QuietComfort 45"],
        "medium"
    ),
    BenchmarkQuestion(
        "Q10",
        "Which gaming consoles in the catalog cost less than ₹35,000?",
        "filtering",
        "Two gaming consoles under ₹35,000: "
        "Xbox Series S at ₹29,990 and Nintendo Switch OLED at ₹34,999.",
        ["Xbox Series S", "Nintendo Switch OLED"],
        "medium"
    ),

    # ── COMPARISON (5) ───────────────────────────────────────────────────────
    BenchmarkQuestion(
        "Q11",
        "Compare the Sony PS5 Disc Edition and the Xbox Series X for a buyer deciding between them.",
        "comparison",
        "PS5 (₹54,990): 10.3 TFLOPS, 825GB SSD, exclusive titles like Spider-Man 2 and God of War. "
        "Xbox Series X (₹51,990): 12 TFLOPS GPU, 1TB SSD, Game Pass Ultimate day-one access. "
        "Xbox is more powerful and slightly cheaper; PS5 has stronger exclusives.",
        ["PS5", "Xbox Series X", "TFLOPS", "SSD"],
        "medium"
    ),
    BenchmarkQuestion(
        "Q12",
        "Compare the Apple MacBook Air M2 and HP Omen 16 for a student who does both coding and gaming.",
        "comparison",
        "MacBook Air M2 (₹1,14,900): Apple M2 chip, silent fanless design, 15-18hr battery, "
        "excellent for coding/development, no discrete GPU for gaming. "
        "HP Omen 16 (₹1,05,990): RTX 3070 8GB, QHD 165Hz display, powerful for gaming and video editing. "
        "For coding: MacBook Air is better. For gaming: HP Omen 16 wins decisively.",
        ["MacBook Air", "HP Omen 16", "gaming", "coding"],
        "hard"
    ),
    BenchmarkQuestion(
        "Q13",
        "Compare Sony WH-1000XM5 vs Sennheiser Momentum 4 for work-from-home use.",
        "comparison",
        "Sony WH-1000XM5 (₹29,990): 30hr battery, industry-leading ANC, LDAC codec. "
        "Sennheiser Momentum 4 (₹39,990): 60hr battery, aptX Adaptive, audiophile-grade sound. "
        "Sony wins on ANC quality and price. Sennheiser wins on battery (60hr vs 30hr) and sound accuracy. "
        "For WFH: Sony is sufficient and more affordable.",
        ["Sony WH-1000XM5", "Sennheiser Momentum 4", "ANC", "battery"],
        "medium"
    ),
    BenchmarkQuestion(
        "Q14",
        "Compare iPad Air M1 and Samsung Galaxy Tab S8 for a college student.",
        "comparison",
        "iPad Air M1 (₹69,900): Apple M1 chip, iPadOS, Apple Pencil support, premium app ecosystem. "
        "Samsung Galaxy Tab S8 (₹64,999): Snapdragon 8 Gen 1, Android, S Pen included, Samsung DeX. "
        "Samsung is cheaper and includes S Pen; iPad has better creative app support. "
        "For Apple users: iPad Air. For Android users: Galaxy Tab S8.",
        ["iPad Air", "Samsung Galaxy Tab S8", "S Pen", "Apple Pencil"],
        "medium"
    ),
    BenchmarkQuestion(
        "Q15",
        "Compare LG OLED C3 and Samsung Crystal 4K for a home theatre setup.",
        "comparison",
        "LG OLED C3 (₹1,39,990): OLED panel, perfect blacks, 4x HDMI 2.1, 120Hz, Dolby Vision IQ, "
        "best gaming TV with 1.2ms response time. "
        "Samsung Crystal 4K (₹52,990): VA LCD, 50Hz, Tizen OS, much cheaper. "
        "For home theatre: LG OLED C3 is vastly superior but nearly 3x the price.",
        ["LG OLED C3", "Samsung Crystal", "OLED", "home theatre"],
        "hard"
    ),

    # ── MULTI-HOP (5) ────────────────────────────────────────────────────────
    BenchmarkQuestion(
        "Q16",
        "I need the best laptop for video editing under ₹1,20,000 with at least 16GB RAM.",
        "multi_hop",
        "Laptops with 16GB RAM under ₹1,20,000: "
        "HP Omen 16 at ₹1,05,990 (RTX 3070, QHD 165Hz display — best for video editing), "
        "Acer Nitro 5 at ₹79,999 (RTX 3060, 16GB), ASUS VivoBook 16X at ₹61,990 (16GB). "
        "Best for video editing: HP Omen 16 with RTX 3070 and QHD display.",
        ["HP Omen 16", "RTX 3070", "16GB"],
        "hard"
    ),
    BenchmarkQuestion(
        "Q17",
        "Which smartphone would you recommend for photography enthusiasts with a budget of ₹30,000?",
        "multi_hop",
        "Best camera smartphones under ₹30,000: "
        "Realme 12 Pro+ at ₹26,999 (50MP Sony IMX890 with OIS, periscope zoom), "
        "Poco X6 Pro at ₹22,999 (64MP), Vivo V29 at ₹34,999 (exceeds budget). "
        "Best recommendation: Realme 12 Pro+ for its Sony IMX890 sensor and optical zoom.",
        ["Realme 12 Pro+", "Sony IMX890", "photography"],
        "hard"
    ),
    BenchmarkQuestion(
        "Q18",
        "I need a 4K TV with 120Hz refresh rate for gaming. What are my options under ₹1,50,000?",
        "multi_hop",
        "Only one TV meets all criteria (4K + 120Hz + under ₹1,50,000): "
        "LG OLED C3 55\" at ₹1,39,990 with 4K OLED, 4x HDMI 2.1, native 120Hz, "
        "VRR, G-Sync/FreeSync, and 1.2ms gaming response time.",
        ["LG OLED C3", "120Hz", "4K"],
        "hard"
    ),
    BenchmarkQuestion(
        "Q19",
        "Find all products with Bluetooth connectivity costing under ₹3,000.",
        "multi_hop",
        "Two products with Bluetooth under ₹3,000: "
        "boAt Rockerz 550 headphone at ₹1,799 (Bluetooth 5.0), "
        "boAt Xtend Smartwatch at ₹2,499 (Bluetooth 5.0).",
        ["boAt Rockerz 550", "boAt Xtend", "1799", "2499"],
        "medium"
    ),
    BenchmarkQuestion(
        "Q20",
        "What is the best gaming setup — a console plus TV — I can assemble under ₹90,000?",
        "multi_hop",
        "Best combinations under ₹90,000: "
        "(1) Xbox Series S (₹29,990) + LG OLED C3 (₹1,39,990) = exceeds budget. "
        "(2) PS5 Digital (₹44,990) + OnePlus TV Y1S Pro (₹34,999) = ₹79,989 ✓. "
        "(3) Xbox Series S (₹29,990) + Sony Bravia X75L (₹74,990) = ₹1,04,980 = exceeds budget. "
        "(4) Xbox Series S (₹29,990) + Mi TV 5X (₹39,999) = ₹69,989 ✓ (budget pick). "
        "Best value: PS5 Digital + OnePlus TV Y1S Pro at ₹79,989.",
        ["PS5 Digital", "OnePlus TV", "Xbox Series S", "Mi TV"],
        "hard"
    ),
]


def get_all_questions() -> List[BenchmarkQuestion]:
    return BENCHMARK


def get_questions_by_category(category: str) -> List[BenchmarkQuestion]:
    return [q for q in BENCHMARK if q.category == category]


def score_answer(question: BenchmarkQuestion, answer: str) -> float:
    """
    Keyword-based accuracy scoring.
    Returns 0.0 (no key terms matched) to 1.0 (all key terms matched).
    """
    answer_lower = answer.lower()
    matched = sum(1 for term in question.key_terms if term.lower() in answer_lower)
    return round(matched / len(question.key_terms), 2) if question.key_terms else 0.0


if __name__ == "__main__":
    print(f"Total benchmark questions: {len(BENCHMARK)}")
    categories = {}
    for q in BENCHMARK:
        categories[q.category] = categories.get(q.category, 0) + 1
    for cat, count in categories.items():
        print(f"  {cat}: {count} questions")
