"""
Synthetic Flipkart-inspired product catalog.
50 products across 8 categories with rich descriptions.
Deterministic — no LLM calls required to generate.
"""

from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional
import json

@dataclass
class Product:
    product_id: str
    name: str
    brand: str
    category: str
    price_inr: int
    rating: float
    specs: Dict[str, str]
    description: str
    keywords: List[str] = field(default_factory=list)

    def to_text(self) -> str:
        """Full text representation used as LLM context."""
        specs_str = " | ".join(f"{k}: {v}" for k, v in self.specs.items())
        return (
            f"[{self.product_id}] {self.name} by {self.brand}\n"
            f"Category: {self.category} | Price: ₹{self.price_inr:,} | Rating: {self.rating}/5\n"
            f"Specs: {specs_str}\n"
            f"Description: {self.description}\n"
        )

    def to_dict(self) -> dict:
        return asdict(self)


# ─────────────────────────────────────────────────────────────────────────────
# CATALOG DATA
# ─────────────────────────────────────────────────────────────────────────────

PRODUCTS: List[Product] = [

    # ── LAPTOPS (10) ──────────────────────────────────────────────────────────
    Product(
        "LP001", "HP Pavilion 15", "HP", "Laptop", 52999, 4.1,
        {"Processor": "Intel Core i5-1235U 12th Gen", "RAM": "8GB DDR4",
         "Storage": "512GB SSD", "GPU": "Intel Iris Xe (Integrated)",
         "Display": "15.6\" FHD IPS 250 nits", "Battery": "41Wh",
         "OS": "Windows 11 Home", "Weight": "1.75 kg"},
        "The HP Pavilion 15 is an everyday laptop suited for students and professionals handling "
        "office productivity, browsing, and light multitasking. Powered by the Intel Core i5-1235U "
        "12th Gen processor with 10 cores, it handles daily workloads smoothly. The 8GB DDR4 RAM "
        "and 512GB SSD ensure fast boot times and snappy application launches. The 15.6-inch FHD "
        "IPS panel delivers clear, colour-accurate visuals for content consumption and document work. "
        "The Intel Iris Xe integrated graphics handles light photo editing and casual 2D gaming. "
        "However, it is not suited for 3D gaming or heavy GPU workloads. Battery life of approximately "
        "7 hours on mixed usage makes it suitable for a day of college or office use.",
        ["student", "office", "productivity", "budget", "no gpu"]
    ),
    Product(
        "LP002", "Lenovo IdeaPad Gaming 3", "Lenovo", "Laptop", 72990, 4.3,
        {"Processor": "AMD Ryzen 5 5600H", "RAM": "8GB DDR4 3200MHz",
         "Storage": "512GB NVMe SSD", "GPU": "NVIDIA RTX 3050 4GB GDDR6",
         "Display": "15.6\" FHD IPS 120Hz", "Battery": "45Wh",
         "OS": "Windows 11 Home", "Weight": "2.2 kg"},
        "The Lenovo IdeaPad Gaming 3 is an entry-level gaming laptop that delivers a solid gaming "
        "experience at an accessible price. The AMD Ryzen 5 5600H processor with 6 cores and 12 threads "
        "handles modern games and creative workloads efficiently. The NVIDIA RTX 3050 4GB GPU enables "
        "smooth gameplay at medium-to-high settings for titles like GTA V, Valorant, CS2, and FIFA. "
        "The 15.6-inch 120Hz display ensures fluid visuals during gameplay, significantly reducing "
        "motion blur. The 512GB NVMe SSD provides fast game load times. This laptop is ideal for "
        "college students who want a balanced device for both gaming and studies. The thermal performance "
        "is adequate for sustained gaming sessions, though it may throttle slightly under extreme loads.",
        ["gaming", "student", "rtx 3050", "amd ryzen", "entry level gaming"]
    ),
    Product(
        "LP003", "ASUS VivoBook 16X", "ASUS", "Laptop", 61990, 4.2,
        {"Processor": "Intel Core i5-12500H", "RAM": "16GB DDR4",
         "Storage": "512GB PCIe SSD", "GPU": "Intel Arc A370M 4GB",
         "Display": "16\" WUXGA IPS 60Hz", "Battery": "70Wh",
         "OS": "Windows 11 Home", "Weight": "1.88 kg"},
        "The ASUS VivoBook 16X stands out with its larger 16-inch WUXGA (1920×1200) display, "
        "offering more screen real estate than typical 15.6-inch laptops. It features the powerful "
        "Intel Core i5-12500H processor with 12 cores, making it excellent for multitasking, "
        "content creation, and programming. The 16GB DDR4 RAM ensures smooth operation across "
        "multiple browser tabs and applications simultaneously. The Intel Arc A370M 4GB discrete "
        "GPU provides light gaming capability and accelerates creative applications. With a 70Wh "
        "battery, it offers up to 9 hours of real-world usage. The WUXGA display with 16:10 aspect "
        "ratio reduces scrolling in documents and code editors. A compelling choice for professionals "
        "and students who prioritize productivity and display quality.",
        ["productivity", "large screen", "16gb ram", "student", "creator"]
    ),
    Product(
        "LP004", "Dell Inspiron 15", "Dell", "Laptop", 47990, 4.0,
        {"Processor": "Intel Core i3-1215U 12th Gen", "RAM": "8GB DDR4",
         "Storage": "256GB SSD", "GPU": "Intel UHD (Integrated)",
         "Display": "15.6\" FHD WVA 120Hz", "Battery": "41Wh",
         "OS": "Windows 11 Home", "Weight": "1.69 kg"},
        "The Dell Inspiron 15 is a budget-friendly laptop designed for everyday computing tasks. "
        "The Intel Core i3-1215U processor handles web browsing, document editing, and video "
        "streaming efficiently. With 8GB DDR4 RAM and a 256GB SSD, it provides adequate storage "
        "for documents and media. Dell's reliability and after-sales service make it a trusted "
        "choice for first-time laptop buyers. The FHD display, though not the brightest, delivers "
        "sufficient clarity for everyday use. The compact and lightweight 1.69 kg chassis makes it "
        "portable. However, the 256GB storage may feel limiting for users with large media libraries. "
        "Ideal for school students, light users, and those on a tight budget.",
        ["budget", "entry level", "student", "office", "dell"]
    ),
    Product(
        "LP005", "Acer Nitro 5", "Acer", "Laptop", 79999, 4.4,
        {"Processor": "Intel Core i7-12700H", "RAM": "16GB DDR4",
         "Storage": "512GB NVMe SSD", "GPU": "NVIDIA RTX 3060 6GB GDDR6",
         "Display": "15.6\" FHD IPS 144Hz", "Battery": "57.5Wh",
         "OS": "Windows 11 Home", "Weight": "2.5 kg"},
        "The Acer Nitro 5 is a mid-range gaming powerhouse that combines the Intel Core i7-12700H "
        "(14 cores, 20 threads) with the NVIDIA RTX 3060 6GB GPU, delivering excellent 1080p gaming "
        "performance. Games like Cyberpunk 2077, Elden Ring, and Call of Duty run at high settings "
        "with smooth framerates on the 144Hz display. The 16GB DDR4 RAM supports heavy gaming and "
        "multitasking without compromising performance. NitroSense software allows thermal and fan "
        "management for sustained gaming. The build quality is sturdy though predominantly plastic. "
        "With a 57.5Wh battery, expect around 4-5 hours on mixed usage. An excellent choice for "
        "gamers who want high performance without crossing the one lakh budget threshold.",
        ["gaming", "rtx 3060", "i7", "mid range", "144hz", "gaming laptop"]
    ),
    Product(
        "LP006", "MSI Thin GF63", "MSI", "Laptop", 68990, 4.2,
        {"Processor": "Intel Core i7-11800H", "RAM": "8GB DDR4",
         "Storage": "512GB NVMe SSD", "GPU": "NVIDIA GTX 1650 4GB GDDR6",
         "Display": "15.6\" FHD IPS 144Hz", "Battery": "51Wh",
         "OS": "Windows 11 Home", "Weight": "1.86 kg"},
        "The MSI Thin GF63 is a slim gaming laptop notable for its lightweight 1.86 kg chassis "
        "while offering a dedicated NVIDIA GTX 1650 4GB GPU. The Intel Core i7-11800H processor "
        "with 8 cores ensures capable performance for both productivity and gaming. The 144Hz IPS "
        "display provides smooth gaming visuals, suitable for competitive titles like Valorant, "
        "CS2, and PUBG at medium-high settings. MSI's cooling system uses dual fans and multiple "
        "heat pipes for thermal management. The thin profile makes it suitable for users who want "
        "gaming capability in a portable form factor. The GTX 1650 is an entry-level dedicated GPU — "
        "capable for esports but not recommended for AAA titles at maximum settings.",
        ["gaming", "thin", "portable", "gtx 1650", "lightweight gaming"]
    ),
    Product(
        "LP007", "HP Omen 16", "HP", "Laptop", 105990, 4.5,
        {"Processor": "Intel Core i7-12700H", "RAM": "16GB DDR5",
         "Storage": "1TB NVMe SSD", "GPU": "NVIDIA RTX 3070 8GB GDDR6",
         "Display": "16.1\" QHD IPS 165Hz", "Battery": "83Wh",
         "OS": "Windows 11 Home", "Weight": "2.45 kg"},
        "The HP Omen 16 is a premium gaming and creator laptop that combines the Intel Core i7-12700H "
        "with the powerful NVIDIA RTX 3070 8GB GPU, enabling high-fidelity 1440p gaming and "
        "professional creative work. The 16.1-inch QHD 165Hz display offers excellent colour accuracy "
        "(sRGB 100%) and sharp visuals ideal for video editing, 3D rendering, and competitive gaming. "
        "The 1TB NVMe SSD and 16GB DDR5 RAM provide ample storage and lightning-fast multitasking. "
        "OMEN Command Center allows per-key RGB lighting customisation and performance tuning. "
        "The 83Wh battery offers around 5-6 hours of productivity usage. An excellent choice for "
        "content creators, video editors, and serious gamers who demand top-tier performance.",
        ["gaming", "creator", "video editing", "rtx 3070", "qhd", "premium"]
    ),
    Product(
        "LP008", "Lenovo ThinkPad E15 Gen 4", "Lenovo", "Laptop", 58990, 4.3,
        {"Processor": "Intel Core i5-1235U 12th Gen", "RAM": "8GB DDR4",
         "Storage": "512GB SSD", "GPU": "Intel Iris Xe (Integrated)",
         "Display": "15.6\" FHD IPS 300 nits", "Battery": "57Wh",
         "OS": "Windows 11 Pro", "Weight": "1.76 kg"},
        "The Lenovo ThinkPad E15 Gen 4 is a business-class laptop built for professionals who "
        "prioritise reliability, security, and productivity. The iconic ThinkPad keyboard — widely "
        "regarded as one of the best laptop keyboards — ensures comfortable long typing sessions. "
        "Windows 11 Pro comes pre-installed, supporting enterprise features like BitLocker encryption "
        "and remote desktop. The robust build quality includes MIL-STD-810H certification for "
        "durability against drops, dust, and temperature extremes. The 57Wh battery delivers "
        "approximately 8-9 hours of productivity use. With integrated Intel Iris Xe graphics, "
        "it handles corporate workloads, video conferencing, and light photo editing. "
        "An ideal choice for corporate professionals, managers, and business travellers.",
        ["business", "office", "professional", "thinkpad", "enterprise", "reliability"]
    ),
    Product(
        "LP009", "ASUS ROG Strix G15", "ASUS", "Laptop", 124990, 4.6,
        {"Processor": "AMD Ryzen 9 5900HX", "RAM": "16GB DDR4 3200MHz",
         "Storage": "1TB PCIe SSD", "GPU": "NVIDIA RTX 3070 8GB GDDR6",
         "Display": "15.6\" FHD IPS 300Hz", "Battery": "90Wh",
         "OS": "Windows 11 Home", "Weight": "2.3 kg"},
        "The ASUS ROG Strix G15 is a flagship gaming laptop engineered for professional esports "
        "players and power users. The AMD Ryzen 9 5900HX (8 cores, 16 threads) paired with the "
        "NVIDIA RTX 3070 8GB delivers exceptional 1080p and 1440p gaming performance. The 300Hz "
        "display is designed for competitive gamers where every millisecond matters — it achieves "
        "sub-3ms response times. ROG Armory Crate software enables fan curve customisation, RGB "
        "synchronisation, and GPU mode switching (discrete, hybrid, or MUX). The 1TB PCIe SSD "
        "ensures rapid load times across all titles. The 90Wh battery and Qi wireless charging "
        "compatibility add convenience. This laptop targets serious gamers who demand the absolute "
        "best performance without compromise.",
        ["gaming", "esports", "rtx 3070", "300hz", "amd ryzen 9", "flagship", "rog"]
    ),
    Product(
        "LP010", "Apple MacBook Air M2", "Apple", "Laptop", 114900, 4.7,
        {"Processor": "Apple M2 (8-core CPU, 8-core GPU)", "RAM": "8GB Unified Memory",
         "Storage": "256GB SSD", "GPU": "Apple M2 (Integrated 8-core)",
         "Display": "13.6\" Liquid Retina 2560×1664", "Battery": "52.6Wh",
         "OS": "macOS Ventura", "Weight": "1.24 kg"},
        "The Apple MacBook Air M2 redefines thin-and-light computing with the revolutionary Apple M2 "
        "chip. The unified memory architecture eliminates the distinction between CPU and GPU memory, "
        "enabling fluid multitasking across demanding creative apps. Final Cut Pro, Xcode, and Logic "
        "Pro run natively on M2, delivering desktop-class performance without active cooling — the "
        "MacBook Air is completely fanless and silent. The 13.6-inch Liquid Retina display with 500 "
        "nits brightness and P3 wide colour gamut is stunning for photo and video review. Battery life "
        "of 15-18 hours is class-leading. The MagSafe charging, improved 1080p webcam, and "
        "Centre Stage make it a compelling productivity machine. However, the 8GB unified memory "
        "and 256GB storage may feel limiting for power users.",
        ["macbook", "apple", "m2", "thin", "light", "silent", "developer", "creative", "macos"]
    ),

    # ── SMARTPHONES (10) ──────────────────────────────────────────────────────
    Product(
        "SP001", "Samsung Galaxy M14 5G", "Samsung", "Smartphone", 13999, 4.1,
        {"Processor": "Samsung Exynos 1330 Octa-core", "RAM": "4GB",
         "Storage": "128GB", "Display": "6.6\" FHD+ Super AMOLED 60Hz",
         "Rear Camera": "50MP + 2MP + 2MP", "Front Camera": "13MP",
         "Battery": "6000mAh", "Charging": "25W", "OS": "Android 13"},
        "The Samsung Galaxy M14 5G offers impressive value in the budget segment with its massive "
        "6000mAh battery — one of the largest in its class — ensuring nearly 2 days of usage on a "
        "single charge. The Exynos 1330 processor handles everyday tasks and light gaming competently. "
        "The 6.6-inch Super AMOLED display delivers vivid, punchy colours ideal for media consumption. "
        "Samsung's One UI is intuitive and feature-rich, with 4 years of OS updates guaranteed. "
        "The 50MP primary camera captures detailed daylight shots. A solid 5G smartphone choice for "
        "budget-conscious buyers who prioritise battery life and display quality.",
        ["budget", "samsung", "5g", "long battery", "amoled", "under 15000"]
    ),
    Product(
        "SP002", "Redmi Note 13 Pro", "Xiaomi", "Smartphone", 17999, 4.3,
        {"Processor": "Snapdragon 7s Gen 2 Octa-core", "RAM": "8GB",
         "Storage": "128GB", "Display": "6.67\" AMOLED 120Hz",
         "Rear Camera": "200MP + 8MP + 2MP", "Front Camera": "16MP",
         "Battery": "5100mAh", "Charging": "67W Turbo", "OS": "Android 13 (MIUI 14)"},
        "The Redmi Note 13 Pro is a camera-centric smartphone offering a 200MP primary sensor — "
        "the highest resolution available in this price range. The Snapdragon 7s Gen 2 ensures "
        "smooth everyday performance and capable gaming. The 6.67-inch AMOLED display with 120Hz "
        "refresh rate delivers fluid scrolling and vibrant visuals. The 67W turbo charging fills "
        "the 5100mAh battery from 0 to 100% in approximately 46 minutes. IP53 rating provides "
        "splash resistance. The 16MP selfie camera with portrait lighting modes makes it an "
        "excellent choice for photography enthusiasts seeking high megapixel count on a budget.",
        ["camera", "200mp", "photography", "budget", "snapdragon", "fast charging", "under 20000"]
    ),
    Product(
        "SP003", "OnePlus Nord CE 3 Lite", "OnePlus", "Smartphone", 19999, 4.0,
        {"Processor": "Snapdragon 695 Octa-core", "RAM": "8GB",
         "Storage": "128GB", "Display": "6.72\" LCD 120Hz",
         "Rear Camera": "108MP + 2MP + 2MP", "Front Camera": "16MP",
         "Battery": "5000mAh", "Charging": "67W SUPERVOOC", "OS": "Android 13 (OxygenOS 13.1)"},
        "The OnePlus Nord CE 3 Lite delivers the clean OxygenOS experience with reliable hardware "
        "at an accessible price. The Snapdragon 695 processor handles multitasking and gaming "
        "smoothly, though it slightly trails Snapdragon 7s Gen 2 rivals. The 108MP camera captures "
        "detailed photos in good lighting conditions. The 67W SUPERVOOC charging is a standout "
        "feature, fully charging the 5000mAh battery in under 50 minutes. OxygenOS is known for "
        "its minimal bloatware and long-term software support. The 120Hz LCD display is responsive "
        "and bright. Ideal for users who value clean software, fast charging, and the OnePlus brand.",
        ["oneplus", "fast charging", "clean software", "budget", "snapdragon 695", "under 20000"]
    ),
    Product(
        "SP004", "Realme 12 Pro+", "Realme", "Smartphone", 26999, 4.2,
        {"Processor": "Snapdragon 7s Gen 2 Octa-core", "RAM": "8GB",
         "Storage": "256GB", "Display": "6.7\" Curved AMOLED 120Hz",
         "Rear Camera": "50MP Sony IMX890 + 64MP + 8MP", "Front Camera": "32MP",
         "Battery": "5000mAh", "Charging": "67W SUPERVOOC", "OS": "Android 14 (Realme UI 5.0)"},
        "The Realme 12 Pro+ is positioned as a camera powerhouse with the flagship-grade Sony IMX890 "
        "sensor at its core. The 50MP Sony IMX890 with OIS captures exceptional low-light photographs "
        "rivalling phones twice its price. The periscope telephoto lens (64MP) provides 3x optical "
        "zoom with excellent subject isolation. The 6.7-inch curved AMOLED display with 120Hz "
        "refresh rate feels premium in hand. With 256GB of storage and 67W fast charging, it is a "
        "well-rounded camera smartphone. The Snapdragon 7s Gen 2 handles most tasks efficiently "
        "but may struggle with extended heavy gaming compared to Snapdragon 8-series chips.",
        ["camera", "sony sensor", "zoom", "photography", "curved display", "realme", "mid range"]
    ),
    Product(
        "SP005", "Apple iPhone 14", "Apple", "Smartphone", 69999, 4.6,
        {"Processor": "Apple A15 Bionic", "RAM": "6GB",
         "Storage": "128GB", "Display": "6.1\" Super Retina XDR OLED 60Hz",
         "Rear Camera": "12MP f/1.5 + 12MP Ultra-wide", "Front Camera": "12MP TrueDepth",
         "Battery": "3279mAh", "Charging": "20W (adapter not included)", "OS": "iOS 16"},
        "The Apple iPhone 14 delivers the signature Apple experience with class-leading build quality, "
        "optimised software performance, and the trusted A15 Bionic chip. While the A15 Bionic is "
        "technically the same chip as the iPhone 13 Pro, Apple's software optimisation ensures "
        "exceptional real-world performance for photography, video editing, and gaming. The 6.1-inch "
        "Super Retina XDR OLED display is accurate and bright (up to 1200 nits peak). Cinematic Mode "
        "enables cinema-quality video at 4K. The Emergency SOS via Satellite is a unique safety "
        "feature. With 5 years of iOS updates and unparalleled app ecosystem, it remains the best "
        "phone for Apple ecosystem users. The 60Hz display and lack of fast charging adapter in box "
        "are notable drawbacks.",
        ["apple", "iphone", "ios", "ecosystem", "premium", "photography", "video"]
    ),
    Product(
        "SP006", "Samsung Galaxy S23 FE", "Samsung", "Smartphone", 49999, 4.3,
        {"Processor": "Samsung Exynos 2200", "RAM": "8GB",
         "Storage": "128GB", "Display": "6.4\" Dynamic AMOLED 120Hz",
         "Rear Camera": "50MP + 12MP + 8MP", "Front Camera": "10MP",
         "Battery": "4500mAh", "Charging": "25W", "OS": "Android 13 (One UI 5.1)"},
        "The Samsung Galaxy S23 FE (Fan Edition) brings flagship design and features to a more "
        "accessible price point. The Exynos 2200 with AMD RDNA 2 GPU delivers strong gaming "
        "performance with ray tracing capability. The 50MP primary camera with optical image "
        "stabilisation captures sharp, colourful photos. The Dynamic AMOLED 120Hz display with "
        "Vision Booster is vivid and readable even in bright sunlight. Samsung's IP68 rating ensures "
        "durability against dust and water. Four years of OS updates and five years of security "
        "patches guarantee long-term software support. A premium mid-range choice for Samsung fans "
        "who want flagship-adjacent features without paying full flagship prices.",
        ["samsung", "flagship", "amoled", "ip68", "5g", "mid-high range"]
    ),
    Product(
        "SP007", "Google Pixel 8", "Google", "Smartphone", 75999, 4.5,
        {"Processor": "Google Tensor G3", "RAM": "8GB",
         "Storage": "128GB", "Display": "6.2\" Actua OLED 120Hz",
         "Rear Camera": "50MP f/1.68 + 12MP Ultra-wide", "Front Camera": "10.5MP",
         "Battery": "4575mAh", "Charging": "27W", "OS": "Android 14"},
        "The Google Pixel 8 is the definitive Android smartphone for users who value AI-powered "
        "photography and pure Android software. The custom Google Tensor G3 chip powers exclusive "
        "AI features including Magic Eraser, Best Take, Photo Unblur, and Audio Magic Eraser. "
        "The 50MP main camera with advanced computational photography consistently produces "
        "stunning, natural-looking photos in all lighting conditions. Seven years of OS updates "
        "and security patches is industry-leading. The Actua OLED display with 2000 nits peak "
        "brightness is exceptional outdoors. Google's call screening and spam detection add "
        "practical value. The Tensor G3 runs slightly warmer than Snapdragon equivalents but "
        "the AI features justify the tradeoff for photography enthusiasts.",
        ["google", "pixel", "ai photography", "stock android", "7 years updates", "premium"]
    ),
    Product(
        "SP008", "Poco X6 Pro", "Poco", "Smartphone", 22999, 4.4,
        {"Processor": "MediaTek Dimensity 8300-Ultra", "RAM": "8GB",
         "Storage": "256GB", "Display": "6.67\" Flow AMOLED 120Hz",
         "Rear Camera": "64MP + 8MP + 2MP", "Front Camera": "16MP",
         "Battery": "5100mAh", "Charging": "67W SUPERVOOC", "OS": "Android 14 (MIUI 14)"},
        "The Poco X6 Pro is a performance-first smartphone targeting mobile gamers on a budget. "
        "The MediaTek Dimensity 8300-Ultra is one of the fastest chips available in its price range, "
        "delivering smooth gameplay in titles like Genshin Impact, BGMI, and COD Mobile at high "
        "settings. The 120Hz AMOLED display with 2400 nits peak brightness and Dolby Vision support "
        "enhances the gaming experience. The 67W fast charging keeps the 5100mAh battery topped up "
        "quickly. The 64MP primary camera is capable in daylight but average in low light. "
        "Poco's MIUI skin has more bloatware compared to OxygenOS. Ideal for gamers who "
        "prioritise raw processing speed over camera quality.",
        ["gaming", "poco", "dimensity", "performance", "fast charging", "under 25000"]
    ),
    Product(
        "SP009", "Vivo V29", "Vivo", "Smartphone", 34999, 4.2,
        {"Processor": "Snapdragon 778G", "RAM": "8GB",
         "Storage": "256GB", "Display": "6.78\" Curved AMOLED 120Hz",
         "Rear Camera": "50MP Sony IMX766 + 8MP + 2MP", "Front Camera": "50MP",
         "Battery": "4600mAh", "Charging": "80W FlashCharge", "OS": "Android 13 (Funtouch OS 13)"},
        "The Vivo V29 is designed for selfie enthusiasts and style-conscious users. The 50MP front "
        "camera with Aura Light ring and Eye Autofocus delivers exceptional portrait selfies. "
        "The 50MP rear Sony IMX766 sensor ensures quality photography. The 6.78-inch curved AMOLED "
        "display with 120Hz refresh rate provides premium aesthetics. The 80W FlashCharge fills the "
        "4600mAh battery in approximately 42 minutes. The Snapdragon 778G delivers competent everyday "
        "performance and gaming. The premium curved glass design with slim profile makes it a head "
        "turner. An excellent choice for users who want a stylish phone with great camera performance.",
        ["selfie", "camera", "vivo", "curved display", "fast charging", "mid range"]
    ),
    Product(
        "SP010", "iQOO 12", "iQOO", "Smartphone", 52999, 4.5,
        {"Processor": "Snapdragon 8 Gen 3", "RAM": "12GB LPDDR5X",
         "Storage": "256GB UFS 4.0", "Display": "6.78\" LTPO AMOLED 144Hz",
         "Rear Camera": "50MP Sony LYT-919 + 64MP + 50MP", "Front Camera": "16MP",
         "Battery": "5000mAh", "Charging": "120W FlashCharge", "OS": "Android 14 (Funtouch OS 14)"},
        "The iQOO 12 is the flagship killer that punches well above its weight class. The Snapdragon "
        "8 Gen 3 processor — the same chip used in phones costing twice as much — delivers top-tier "
        "performance for gaming, video editing, and AI workloads. The 144Hz LTPO AMOLED display "
        "intelligently adjusts refresh rate between 1Hz and 144Hz for battery optimisation. "
        "The 120W ultra-fast charging fills the 5000mAh battery in just 22 minutes — an industry "
        "record in this segment. The 50MP Sony LYT-919 primary sensor captures flagship-grade photos. "
        "The Monster Gaming Mode with 4D game vibration enhances mobile gaming immersion. "
        "An exceptional value flagship that beats phones like Samsung S24+ and iPhone 15 in raw "
        "performance benchmarks.",
        ["flagship killer", "gaming", "snapdragon 8 gen 3", "120w charging", "performance", "iqoo"]
    ),

    # ── HEADPHONES (5) ───────────────────────────────────────────────────────
    Product(
        "HP001", "Sony WH-1000XM5", "Sony", "Headphone", 29990, 4.7,
        {"Type": "Over-ear, Closed-back", "ANC": "Yes (Industry-leading)",
         "Battery": "30 hours (ANC on)", "Bluetooth": "5.2",
         "Codec": "LDAC, AAC, SBC", "Driver": "30mm",
         "Weight": "250g", "Foldable": "No"},
        "The Sony WH-1000XM5 sets the benchmark for wireless noise-cancelling headphones. "
        "Eight microphones and two processors deliver industry-leading ANC that virtually "
        "eliminates ambient noise in offices, flights, and busy environments. The 30-hour "
        "battery life with ANC enabled and 3-minute quick charge (3 hours playback) make "
        "it perfect for travel. Multipoint connection allows simultaneous pairing with two "
        "devices. Sony's LDAC codec at 990kbps provides near-lossless wireless audio. "
        "The 30mm drivers tuned by Sony's sound engineers deliver rich, detailed sound. "
        "Auto-pause on removal and Speak-to-Chat for automatic conversation detection add "
        "practical convenience. The best overall wireless headphones for commuters and "
        "work-from-home professionals.",
        ["anc", "noise cancelling", "premium", "work from home", "travel", "sony", "audiophile"]
    ),
    Product(
        "HP002", "Bose QuietComfort 45", "Bose", "Headphone", 32999, 4.5,
        {"Type": "Over-ear, Closed-back", "ANC": "Yes",
         "Battery": "24 hours (ANC on)", "Bluetooth": "5.1",
         "Codec": "AAC, SBC", "Driver": "40mm",
         "Weight": "238g", "Foldable": "Yes"},
        "The Bose QuietComfort 45 continues Bose's legacy of exceptional noise cancellation and "
        "comfort. The proprietary TriPort acoustic architecture delivers Bose's signature deep, "
        "balanced sound signature that is pleasing for extended listening. The lightweight 238g "
        "frame with plush ear cushions and headband padding makes it exceptionally comfortable "
        "for all-day wear. Quiet mode eliminates noise while Aware mode lets ambient sound in "
        "for situational awareness. The foldable design enhances portability for travel. "
        "Battery life of 24 hours is slightly less than Sony XM5 but remains sufficient for "
        "long journeys. Bose Connect app offers EQ customisation and noise cancelling levels. "
        "An excellent choice for professionals who prioritise comfort and proven Bose sound.",
        ["anc", "bose", "comfort", "travel", "premium", "work from home"]
    ),
    Product(
        "HP003", "JBL Tune 760NC", "JBL", "Headphone", 6999, 4.2,
        {"Type": "Over-ear, Closed-back", "ANC": "Yes (Adaptive)",
         "Battery": "35 hours (ANC off), 25 hours (ANC on)", "Bluetooth": "5.0",
         "Codec": "AAC, SBC", "Driver": "40mm",
         "Weight": "232g", "Foldable": "Yes"},
        "The JBL Tune 760NC is the most affordable headphone in this comparison to offer genuine "
        "Active Noise Cancellation. The adaptive ANC effectively reduces low-frequency noise "
        "like engine hum and air conditioner sound. The 35-hour battery (25 with ANC) is "
        "outstanding for the price. JBL's Pure Bass sound profile delivers punchy, bass-forward "
        "audio preferred for pop, hip-hop, and EDM genres. The foldable design fits neatly into "
        "a bag. The build is primarily plastic but feels sturdy. Calling quality is acceptable "
        "for the price. An excellent entry-level ANC headphone for budget-conscious users who "
        "do not want to compromise on noise cancellation capability.",
        ["budget anc", "affordable", "jbl", "bass", "long battery", "under 10000"]
    ),
    Product(
        "HP004", "boAt Rockerz 550", "boAt", "Headphone", 1799, 4.0,
        {"Type": "Over-ear, Closed-back", "ANC": "No",
         "Battery": "20 hours", "Bluetooth": "5.0",
         "Codec": "SBC", "Driver": "40mm",
         "Weight": "220g", "Foldable": "Yes"},
        "The boAt Rockerz 550 is the most budget-friendly headphone in the catalog, offering "
        "20 hours of wireless playback without any active noise cancellation. The 40mm dynamic "
        "drivers deliver boAt's signature bass-heavy sound profile that suits casual music "
        "listening. The padded ear cushions and headband provide reasonable comfort for "
        "moderate listening sessions. The foldable design enhances portability. Voice assistant "
        "support (Alexa and Google) adds hands-free convenience. At ₹1,799, it is excellent "
        "value for students and casual listeners who want Bluetooth headphones without "
        "spending significantly. Not recommended for professionals requiring accurate sound "
        "reproduction or noise cancellation.",
        ["budget", "boat", "casual", "student", "under 2000", "value"]
    ),
    Product(
        "HP005", "Sennheiser Momentum 4", "Sennheiser", "Headphone", 39990, 4.6,
        {"Type": "Over-ear, Closed-back", "ANC": "Yes (Adaptive)",
         "Battery": "60 hours (ANC on)", "Bluetooth": "5.2",
         "Codec": "aptX Adaptive, AAC, SBC", "Driver": "42mm",
         "Weight": "293g", "Foldable": "Yes"},
        "The Sennheiser Momentum 4 is the audiophile's choice for wireless noise-cancelling "
        "headphones, offering the industry's best battery life at 60 hours with ANC enabled. "
        "The 42mm transducers tuned by Sennheiser's Ennova audio labs deliver exceptional "
        "sound accuracy and staging. aptX Adaptive codec provides adaptive bitrate streaming "
        "for the best wireless audio quality. The Sound Check app enables professional-grade "
        "parametric EQ customisation. The foldable design and premium materials — metal headband, "
        "Alcantara ear pads — justify the premium price. Multipoint connection and USB-C audio "
        "passthrough add versatility. The definitive headphone for audiophiles who refuse to "
        "compromise on sound quality or battery life.",
        ["audiophile", "premium", "60hr battery", "sennheiser", "anc", "best battery"]
    ),

    # ── TABLETS (5) ───────────────────────────────────────────────────────────
    Product(
        "TB001", "Apple iPad Air (M1)", "Apple", "Tablet", 69900, 4.7,
        {"Processor": "Apple M1 (8-core CPU)", "RAM": "8GB",
         "Storage": "64GB", "Display": "10.9\" Liquid Retina 2360×1640",
         "Rear Camera": "12MP", "Front Camera": "12MP Ultra-wide (Centre Stage)",
         "Battery": "28.65Wh", "Connectivity": "Wi-Fi 6, Bluetooth 5.0",
         "OS": "iPadOS 16"},
        "The Apple iPad Air with M1 chip brings desktop-class computing to a portable tablet. "
        "The M1 chip is the same silicon used in MacBook Air and Pro laptops, enabling "
        "pro-level apps like Procreate, Affinity Photo, and Final Cut Pro for iPad to run "
        "flawlessly. The 10.9-inch Liquid Retina display with True Tone, P3 wide colour, "
        "and ProMotion-adjacent technology delivers stunning visuals. Centre Stage on the "
        "front 12MP ultra-wide camera automatically keeps users centred during video calls. "
        "Apple Pencil (2nd gen) and Magic Keyboard compatibility make it a laptop replacement "
        "for many tasks. USB-C with up to 40Gbps Thunderbolt enables external display output. "
        "The best tablet for creative professionals, students, and iPad power users.",
        ["apple", "ipad", "m1", "creative", "student", "pencil support", "premium tablet"]
    ),
    Product(
        "TB002", "Samsung Galaxy Tab S8", "Samsung", "Tablet", 64999, 4.5,
        {"Processor": "Snapdragon 8 Gen 1", "RAM": "8GB LPDDR5",
         "Storage": "128GB UFS 3.1", "Display": "11\" LTPS TFT 120Hz 2560×1600",
         "Rear Camera": "13MP + 6MP Ultra-wide", "Front Camera": "12MP",
         "Battery": "8000mAh", "Connectivity": "Wi-Fi 6E, Bluetooth 5.2",
         "OS": "Android 12 (One UI 4.1)"},
        "The Samsung Galaxy Tab S8 is the premium Android tablet that competes directly with "
        "the iPad Air. The Snapdragon 8 Gen 1 — a top-tier 2022 mobile processor — handles "
        "multitasking, gaming, and creative apps without hesitation. The 11-inch LTPS display "
        "with 120Hz refresh rate renders content smoothly. Samsung DeX mode transforms the "
        "tablet into a desktop-like experience when connected to a monitor via USB-C. "
        "The included S Pen stylus with sub-2.8ms latency is excellent for note-taking and "
        "sketching. Wi-Fi 6E support ensures the fastest wireless connectivity. "
        "Four years of OS updates and five years of security patches guarantee longevity. "
        "An excellent Android alternative to the iPad for Samsung ecosystem users.",
        ["samsung", "android tablet", "s pen", "dex mode", "premium", "student"]
    ),
    Product(
        "TB003", "Lenovo Tab P12 Pro", "Lenovo", "Tablet", 54999, 4.4,
        {"Processor": "Snapdragon 870", "RAM": "8GB LPDDR5",
         "Storage": "256GB UFS 3.1", "Display": "12.6\" AMOLED 2K 120Hz",
         "Rear Camera": "13MP + 5MP", "Front Camera": "8MP",
         "Battery": "10200mAh", "Connectivity": "Wi-Fi 6, Bluetooth 5.2",
         "OS": "Android 12 (ZUI 13)"},
        "The Lenovo Tab P12 Pro stands out with its impressive 12.6-inch 2K AMOLED display — "
        "the largest and highest quality screen in this tablet segment. The AMOLED technology "
        "with 120Hz refresh rate delivers deep blacks, vivid colours, and smooth scrolling "
        "ideal for multimedia consumption. The 10200mAh battery ensures all-day usage "
        "without charging anxiety. The Snapdragon 870 is a capable chipset for this use case. "
        "The Precision Pen 3 supports 4096 pressure levels for detailed artistic work. "
        "The optional keyboard attachment enables productivity use cases. Dolby Atmos speaker "
        "system with four speakers provides immersive audio. Best for users who want a large "
        "screen multimedia and productivity tablet at a competitive price.",
        ["large screen", "amoled tablet", "multimedia", "productivity", "lenovo", "256gb"]
    ),
    Product(
        "TB004", "Realme Pad 2", "Realme", "Tablet", 17999, 4.0,
        {"Processor": "Helio G99 Octa-core", "RAM": "6GB",
         "Storage": "128GB", "Display": "11.5\" LCD 90Hz 2000×1200",
         "Rear Camera": "8MP", "Front Camera": "8MP",
         "Battery": "8360mAh", "Connectivity": "Wi-Fi 5, Bluetooth 5.0",
         "OS": "Android 13 (Realme UI 4.0 Pad Edition)"},
        "The Realme Pad 2 is the most affordable entry in this tablet lineup, offering a "
        "large 11.5-inch display and decent performance for everyday tablet tasks at a "
        "budget price. The Helio G99 handles light gaming, video streaming, and productivity "
        "apps smoothly. The 90Hz LCD panel provides smoother scrolling than standard 60Hz "
        "budget tablets. The 8360mAh battery supports extended usage sessions. Four Dolby "
        "Atmos speakers deliver surprisingly good audio for a budget tablet. Ideal for "
        "students, kids, and users who need a large-screen device primarily for "
        "media consumption, e-learning, and light productivity without spending heavily.",
        ["budget tablet", "student", "media", "large screen", "affordable", "under 20000"]
    ),
    Product(
        "TB005", "OnePlus Pad", "OnePlus", "Tablet", 37999, 4.3,
        {"Processor": "MediaTek Dimensity 9000", "RAM": "8GB LPDDR5X",
         "Storage": "128GB UFS 3.1", "Display": "11.61\" LCD 144Hz 2800×2000",
         "Rear Camera": "13MP", "Front Camera": "8MP",
         "Battery": "9510mAh", "Connectivity": "Wi-Fi 6E, Bluetooth 5.3",
         "OS": "Android 13 (OxygenOS 13.2)"},
        "The OnePlus Pad delivers a compelling combination of flagship-grade performance and "
        "a 144Hz LCD display at a mid-range price. The MediaTek Dimensity 9000 processor "
        "competes with Snapdragon 8 Gen 1 in most benchmarks, enabling smooth gaming, "
        "multitasking, and creative workflows. The 11.61-inch 144Hz display with 2.8K "
        "resolution is the smoothest in its price range. OxygenOS provides a clean, "
        "bloatware-free Android experience optimised for tablets. The stylus support "
        "(OnePlus Stylo sold separately) enables note-taking and sketching. "
        "Wi-Fi 6E support ensures ultra-fast wireless speeds. An excellent choice for "
        "users wanting near-flagship tablet performance at a mid-range price.",
        ["oneplus", "144hz", "performance", "mid range tablet", "wifi 6e", "clean software"]
    ),

    # ── SMART TVs (5) ────────────────────────────────────────────────────────
    Product(
        "TV001", "Samsung Crystal 4K 55\"", "Samsung", "Smart TV", 52990, 4.2,
        {"Resolution": "4K UHD (3840×2160)", "Panel": "VA LCD",
         "Refresh Rate": "50Hz", "HDR": "HDR10+", "OS": "Tizen 7.0",
         "Sound": "20W 2.0 channel", "HDMI": "3x HDMI 2.0",
         "Smart Features": "Alexa Built-in, SmartThings"},
        "The Samsung Crystal 4K 55-inch is Samsung's entry-level 4K smart TV with Crystal "
        "Processor 4K that upscales lower-resolution content to near-4K quality. The VA "
        "LCD panel delivers deep blacks and high contrast ratios compared to IPS alternatives. "
        "Samsung's Tizen smart platform provides access to all major streaming apps with "
        "a responsive, intuitive interface. The AirSlim panel design (only 23.4mm thick) "
        "hangs elegantly on walls. HDR10+ support enhances highlights and shadows in "
        "compatible content. Alexa and SmartThings integration enable voice control and "
        "smart home connectivity. The 50Hz panel is sufficient for streaming content but "
        "not optimal for gaming (limited to 60fps at 4K). A solid choice for households "
        "primarily streaming content on a budget.",
        ["samsung", "4k tv", "smart tv", "streaming", "tizen", "budget tv"]
    ),
    Product(
        "TV002", "LG OLED C3 55\"", "LG", "Smart TV", 139990, 4.8,
        {"Resolution": "4K UHD (3840×2160)", "Panel": "OLED Evo",
         "Refresh Rate": "120Hz", "HDR": "Dolby Vision IQ, HDR10, HLG",
         "OS": "webOS 23", "Sound": "60W 2.2 channel with Dolby Atmos",
         "HDMI": "4x HDMI 2.1 (48Gbps)", "Smart Features": "AI ThinQ, Apple AirPlay 2"},
        "The LG OLED C3 55-inch is widely regarded as the best TV for home theatre enthusiasts "
        "and gamers. The OLED Evo panel delivers perfect pixel-level blacks — each pixel turns "
        "off independently, achieving infinite contrast ratios impossible with LCD technology. "
        "All four HDMI ports support HDMI 2.1 with 48Gbps bandwidth, enabling 4K 120fps, "
        "Variable Refresh Rate (VRR), and G-Sync/FreeSync Premium compatibility for console "
        "and PC gaming. Dolby Vision IQ dynamically adjusts HDR metadata based on ambient "
        "light. The α9 Gen6 AI processor handles scene-by-scene optimisation. With PS5 "
        "and Xbox Series X Game Optimiser mode, response time drops to 1.2ms. "
        "The reference-class home theatre TV that defines the segment.",
        ["oled tv", "gaming tv", "home theatre", "4k 120hz", "premium tv", "lg", "dolby vision"]
    ),
    Product(
        "TV003", "Sony Bravia X75L 55\"", "Sony", "Smart TV", 74990, 4.4,
        {"Resolution": "4K UHD (3840×2160)", "Panel": "IPS LCD",
         "Refresh Rate": "60Hz", "HDR": "HDR10, HLG, Dolby Vision",
         "OS": "Google TV", "Sound": "20W 2.0 with Dolby Audio",
         "HDMI": "4x HDMI (2x HDMI 2.0, 2x HDMI 2.0)", "Smart Features": "Google Assistant, Chromecast built-in"},
        "The Sony Bravia X75L 55-inch combines Sony's renowned picture processing with the "
        "intuitive Google TV platform. The X1 processor analyses content in real-time and "
        "upscales it with Sony's unique TRILUMINOS PRO colour technology. Google TV's "
        "recommendations surface content across all subscribed streaming platforms. "
        "Dolby Vision, HDR10, and HLG support ensure compatibility with all major HDR "
        "formats. The IPS panel offers good wide-viewing-angle performance, though "
        "contrast ratios are lower than VA or OLED panels. Google Assistant and Chromecast "
        "built-in enable seamless smart home integration. Best for households already "
        "invested in the Google ecosystem who want reliable Sony picture quality.",
        ["sony", "4k tv", "google tv", "smart tv", "dolby vision", "mid range tv"]
    ),
    Product(
        "TV004", "Mi TV 5X 55\"", "Xiaomi", "Smart TV", 39999, 4.1,
        {"Resolution": "4K UHD (3840×2160)", "Panel": "VA LCD",
         "Refresh Rate": "60Hz", "HDR": "HDR10, HLG",
         "OS": "Android TV 11 (PatchWall+)", "Sound": "30W 2.0 with Dolby Audio",
         "HDMI": "3x HDMI", "Smart Features": "Google Assistant, Alexa"},
        "The Mi TV 5X 55-inch offers outstanding value for a 4K smart TV with a bezel-less "
        "design and robust feature set at a highly competitive price. The VA panel delivers "
        "decent contrast and colour, suitable for a darkened home environment. Android TV 11 "
        "provides access to Google Play Store with thousands of apps, and PatchWall UI "
        "offers a curated content discovery experience with local OTT integrations. "
        "The 30W speaker system with Dolby Audio provides satisfying room-filling sound. "
        "The slim 6.9mm metallic frame design looks premium. 3x HDMI ports accommodate "
        "multiple devices. Google Assistant and Alexa voice control add smart convenience. "
        "Ideal for families wanting a large 4K smart TV without a large budget.",
        ["xiaomi", "mi tv", "budget tv", "4k", "android tv", "value tv", "under 40000"]
    ),
    Product(
        "TV005", "OnePlus TV Y1S Pro 55\"", "OnePlus", "Smart TV", 34999, 4.0,
        {"Resolution": "4K UHD (3840×2160)", "Panel": "VA LCD",
         "Refresh Rate": "60Hz", "HDR": "HDR10+", "OS": "Android TV 11",
         "Sound": "30W 2.1 with Dolby Audio", "HDMI": "3x HDMI",
         "Smart Features": "Google Assistant, Alexa, OxygenPlay"},
        "The OnePlus TV Y1S Pro 55-inch delivers the budget 4K smart TV experience with "
        "Android TV 11 and OnePlus's OxygenPlay content discovery platform. The VA panel "
        "with 4K resolution and HDR10+ support renders streaming content attractively. "
        "The Gamma Engine processes colours to deliver consistent, accurate visuals. "
        "The 2.1 channel speaker system with a dedicated subwoofer driver provides "
        "deeper bass compared to typical 2.0 setups. OnePlus's clean Android TV "
        "implementation has minimal bloatware. The Oxygen Connect app enables one-tap "
        "mirroring from OnePlus phones. A strong value proposition for buyers in the "
        "budget 4K TV segment.",
        ["oneplus tv", "budget 4k", "4k tv", "android tv", "value", "under 35000"]
    ),

    # ── CAMERAS (5) ───────────────────────────────────────────────────────────
    Product(
        "CM001", "Canon EOS 1500D", "Canon", "Camera", 34990, 4.3,
        {"Type": "DSLR", "Sensor": "24.1MP APS-C CMOS",
         "Autofocus": "9-point AF", "Burst": "3fps",
         "Video": "1080p/30fps", "ISO": "100-6400",
         "Viewfinder": "Optical", "Battery": "500 shots/charge",
         "Connectivity": "Wi-Fi, NFC"},
        "The Canon EOS 1500D is the ideal entry-level DSLR for photography beginners. "
        "The 24.1MP APS-C sensor produces detailed, vibrant images across a wide "
        "ISO range. Canon's DIGIC 4+ processor handles image processing with minimal "
        "noise up to ISO 1600. The 9-point autofocus system locks on subjects quickly "
        "in most lighting conditions. The optical viewfinder provides a natural, "
        "lag-free composition experience. The beginner-friendly Creative Auto mode "
        "and guided menus help new photographers understand exposure and composition. "
        "The extensive Canon EF/EF-S lens ecosystem provides upgrade paths for years. "
        "Wi-Fi and NFC enable wireless image transfer to smartphones. "
        "A reliable, proven camera for photography enthusiasts starting their journey.",
        ["dslr", "beginner camera", "canon", "photography", "entry level", "interchangeable lens"]
    ),
    Product(
        "CM002", "Nikon D3500", "Nikon", "Camera", 31990, 4.4,
        {"Type": "DSLR", "Sensor": "24.2MP APS-C BSI-CMOS",
         "Autofocus": "11-point AF", "Burst": "5fps",
         "Video": "1080p/60fps", "ISO": "100-25600",
         "Viewfinder": "Optical", "Battery": "1500 shots/charge",
         "Connectivity": "Bluetooth"},
        "The Nikon D3500 is widely considered the best beginner DSLR for its exceptional "
        "battery life of 1500 shots per charge — nearly 3x the Canon 1500D. The 24.2MP "
        "BSI-CMOS sensor captures impressive detail, and the 11-point AF system provides "
        "more tracking points than its Canon counterpart. The Guide Mode interactively "
        "teaches exposure settings, helping beginners learn photography fundamentals. "
        "The compact, lightweight body (415g without lens) makes it highly portable. "
        "Bluetooth connectivity enables wireless transfer. The 1080p/60fps video is "
        "practical for capturing events. The extensive Nikon F-mount lens ecosystem "
        "offers significant creative expansion. Excellent for travel photography and "
        "beginners who want outstanding battery performance.",
        ["dslr", "nikon", "beginner", "battery life", "lightweight", "travel photography"]
    ),
    Product(
        "CM003", "Sony Alpha ZV-E10", "Sony", "Camera", 54990, 4.5,
        {"Type": "Mirrorless", "Sensor": "24.2MP APS-C Exmor CMOS",
         "Autofocus": "425-point Phase-detect AF", "Burst": "11fps",
         "Video": "4K/30fps, 1080p/120fps", "ISO": "100-32000",
         "Viewfinder": "None (LCD only)", "Battery": "440 shots/charge",
         "Connectivity": "Wi-Fi, Bluetooth, USB-C streaming"},
        "The Sony ZV-E10 is purpose-built for video creators and vloggers who want "
        "cinema-quality footage with the flexibility of a mirrorless system. The 24.2MP "
        "APS-C sensor with 425-point phase-detect autofocus delivers the subject-tracking "
        "performance Sony is famous for — faces and eyes are tracked seamlessly. "
        "The product showcase mode automatically adjusts focus when showing items to "
        "the camera — perfect for review creators and unboxing channels. USB-C direct "
        "streaming enables use as a high-quality webcam. The directional 3-capsule mic "
        "reduces wind noise for outdoor recording. The 4K video is slightly cropped but "
        "highly detailed. Sony E-mount lens compatibility provides access to a premium "
        "lens ecosystem. The definitive choice for YouTube creators and vloggers.",
        ["mirrorless", "vlog camera", "video creator", "youtube", "4k video", "autofocus", "sony"]
    ),
    Product(
        "CM004", "Fujifilm X-T30 II", "Fujifilm", "Camera", 87999, 4.6,
        {"Type": "Mirrorless", "Sensor": "26.1MP APS-C X-Trans CMOS 4",
         "Autofocus": "425-point Face/Eye AF", "Burst": "30fps",
         "Video": "4K/30fps, 1080p/240fps", "ISO": "160-12800",
         "Viewfinder": "2.36M-dot EVF", "Battery": "380 shots/charge",
         "Connectivity": "Wi-Fi, Bluetooth"},
        "The Fujifilm X-T30 II is the compact mirrorless choice for serious photographers "
        "who value unique film simulation modes and retro aesthetics. The 26.1MP X-Trans "
        "CMOS 4 sensor and X-Processor 4 deliver 18 Fujifilm film simulations — including "
        "Classic Chrome, Velvia, and Acros — producing stunning JPEG images straight from "
        "the camera without post-processing. The 30fps electronic burst rate is exceptional "
        "for wildlife and sports photography. The compact, retro body with dedicated dials "
        "for ISO, shutter speed, and exposure compensation enables intuitive manual control. "
        "The 1080p/240fps slow-motion video is unique at this price. An excellent choice for "
        "photography enthusiasts who appreciate analogue aesthetics and unique colour science.",
        ["mirrorless", "fujifilm", "film simulation", "photography enthusiast", "retro", "compact"]
    ),
    Product(
        "CM005", "GoPro Hero 12 Black", "GoPro", "Camera", 44500, 4.5,
        {"Type": "Action Camera", "Sensor": "27MP",
         "Stabilisation": "HyperSmooth 6.0", "Burst": "N/A",
         "Video": "5.3K/60fps, 4K/120fps", "ISO": "100-3200",
         "Viewfinder": "None (Touch screen)", "Battery": "156 min",
         "Connectivity": "Wi-Fi, Bluetooth, GPS, Waterproof 10m"},
        "The GoPro Hero 12 Black is the ultimate action camera for adventure sports "
        "enthusiasts, travel videographers, and outdoor creators. HyperSmooth 6.0 "
        "produces gimbal-like stabilisation even during running, cycling, or diving — "
        "without an external gimbal. The 5.3K 60fps and 4K 120fps video modes capture "
        "ultra-smooth slow-motion footage. The camera is waterproof up to 10m without "
        "any housing. Max Lens Mod 2.0 compatibility enables a 177-degree ultra-wide "
        "view and improved HorizonLock (level horizon even at 360-degree rotation). "
        "Voice control, GPS tracking, and the Quik app for automated highlight reels "
        "streamline content creation. The definitive choice for action sports, travel "
        "vlogs, and waterproof recording situations.",
        ["action camera", "gopro", "waterproof", "adventure", "vlog", "sports", "4k"]
    ),

    # ── GAMING CONSOLES (5) ───────────────────────────────────────────────────
    Product(
        "GC001", "Sony PlayStation 5 (Disc)", "Sony", "Gaming Console", 54990, 4.8,
        {"Processor": "AMD Zen 2 (8 cores @ 3.5GHz)", "GPU": "AMD RDNA 2 (10.3 TFLOPS)",
         "RAM": "16GB GDDR6", "Storage": "825GB Custom NVMe SSD",
         "Max Resolution": "4K 120fps, 8K", "Ray Tracing": "Yes",
         "Disc Drive": "Yes (4K Blu-ray)", "Controller": "DualSense"},
        "The Sony PlayStation 5 with disc drive is the definitive next-generation gaming console "
        "for PlayStation enthusiasts. The AMD RDNA 2 GPU with 10.3 TFLOPS delivers stunning "
        "4K visuals in titles like Spider-Man 2, Ratchet and Clank: Rift Apart, and Demon's Souls. "
        "The revolutionary DualSense controller introduces haptic feedback and adaptive triggers "
        "that physically simulate game environments — feeling rain, mud resistance, or bowstring "
        "tension. The ultra-fast 825GB custom NVMe SSD eliminates loading screens in most titles. "
        "PlayStation exclusive games including God of War Ragnarok, Ghost of Tsushima, and "
        "Horizon Forbidden West are industry-defining experiences. PS Now game streaming service "
        "provides access to hundreds of PS3 and PS4 titles. The disc drive enables physical game "
        "purchases and 4K Blu-ray playback. The premium console for serious PlayStation fans.",
        ["ps5", "playstation", "gaming console", "4k gaming", "exclusive games", "dualsense"]
    ),
    Product(
        "GC002", "Microsoft Xbox Series X", "Microsoft", "Gaming Console", 51990, 4.7,
        {"Processor": "AMD Zen 2 (8 cores @ 3.8GHz)", "GPU": "AMD RDNA 2 (12 TFLOPS)",
         "RAM": "16GB GDDR6", "Storage": "1TB Custom NVMe SSD",
         "Max Resolution": "4K 120fps, 8K", "Ray Tracing": "Yes",
         "Disc Drive": "Yes (4K Blu-ray)", "Controller": "Xbox Wireless Controller"},
        "The Microsoft Xbox Series X is the most powerful gaming console available, with 12 "
        "TFLOPS of GPU performance surpassing the PS5's 10.3 TFLOPS. The 1TB Custom NVMe SSD "
        "provides more storage than the PS5 at launch and features Xbox Velocity Architecture "
        "for near-instant load times. Xbox Game Pass Ultimate is the best value gaming "
        "subscription — day-one access to over 100 first-party and third-party titles. "
        "Quick Resume enables saving state across multiple games simultaneously, switching "
        "between games in seconds. FPS Boost technology upgrades older games to higher "
        "framerates. Microsoft's focus on backwards compatibility means thousands of Xbox "
        "One, 360, and original Xbox games work natively. The definitive choice for Game "
        "Pass subscribers and users who value raw performance and value.",
        ["xbox series x", "microsoft", "gaming console", "4k gaming", "game pass", "powerful"]
    ),
    Product(
        "GC003", "Nintendo Switch OLED", "Nintendo", "Gaming Console", 34999, 4.6,
        {"Processor": "NVIDIA Tegra X1+ (custom)", "GPU": "256-core Maxwell",
         "RAM": "4GB LPDDR4X", "Storage": "64GB (expandable microSD)",
         "Max Resolution": "1080p (TV mode), 720p (handheld)", "Ray Tracing": "No",
         "Display": "7\" OLED 720p (handheld mode)", "Controller": "Joy-Con"},
        "The Nintendo Switch OLED redefines the gaming experience by being the only console "
        "that transitions seamlessly between home console and handheld modes. The 7-inch OLED "
        "screen in handheld mode delivers vivid, sharp visuals with improved colour accuracy "
        "and contrast over the original LCD. Nintendo's exclusive game library — The Legend of "
        "Zelda: Tears of the Kingdom, Super Mario Odyssey, Pokémon Scarlet/Violet, and "
        "Animal Crossing — offers experiences impossible anywhere else. The Joy-Con controllers "
        "with HD Rumble enable unique gameplay mechanics. Online multiplayer is supported via "
        "Nintendo Switch Online subscription. The enhanced dock with a LAN port and adjustable "
        "stand improves tabletop mode. Ideal for families, children, and gaming enthusiasts "
        "who want a unique portable gaming experience.",
        ["nintendo switch", "portable gaming", "family gaming", "oled", "handheld console", "zelda"]
    ),
    Product(
        "GC004", "Sony PlayStation 5 Digital Edition", "Sony", "Gaming Console", 44990, 4.6,
        {"Processor": "AMD Zen 2 (8 cores @ 3.5GHz)", "GPU": "AMD RDNA 2 (10.3 TFLOPS)",
         "RAM": "16GB GDDR6", "Storage": "825GB Custom NVMe SSD",
         "Max Resolution": "4K 120fps, 8K", "Ray Tracing": "Yes",
         "Disc Drive": "No (Digital only)", "Controller": "DualSense"},
        "The Sony PlayStation 5 Digital Edition delivers identical gaming performance to the "
        "disc-based PS5 at a lower price point, sacrificing only the 4K Blu-ray disc drive. "
        "All PS5 game titles available digitally through PlayStation Store are accessible. "
        "PS Plus Essential subscription provides 2-3 free games monthly. The 825GB custom "
        "NVMe SSD and DualSense controller with haptic feedback and adaptive triggers are "
        "identical to the disc PS5. The slimmer, lighter design (without disc drive) makes "
        "it marginally more compact. Ideal for users who exclusively purchase digital games "
        "and want to save ₹10,000 compared to the disc version. Note that physical game "
        "trading and second-hand disc purchases are not possible.",
        ["ps5 digital", "playstation", "digital gaming", "4k gaming", "dualsense", "budget ps5"]
    ),
    Product(
        "GC005", "Microsoft Xbox Series S", "Microsoft", "Gaming Console", 29990, 4.4,
        {"Processor": "AMD Zen 2 (8 cores @ 3.6GHz)", "GPU": "AMD RDNA 2 (4 TFLOPS)",
         "RAM": "10GB GDDR6", "Storage": "512GB Custom NVMe SSD",
         "Max Resolution": "1440p 120fps, 4K upscaled", "Ray Tracing": "Yes",
         "Disc Drive": "No (Digital only)", "Controller": "Xbox Wireless Controller"},
        "The Microsoft Xbox Series S is the most affordable next-generation gaming console "
        "and the best entry point for Xbox Game Pass Ultimate. At ₹29,990, it is "
        "significantly cheaper than the PS5 Digital or Switch OLED. The 4 TFLOPS GPU "
        "targets 1440p gaming rather than native 4K, though Microsoft's AI upscaling "
        "delivers near-4K quality on compatible TVs. Xbox Game Pass Ultimate on launch "
        "day includes over 100 games — offering exceptional value. Quick Resume works "
        "identically to Xbox Series X. The compact, all-white design is the smallest "
        "console in its class. The 512GB storage may feel limiting given modern game sizes. "
        "Best for budget-conscious gamers who want next-gen gaming and Game Pass value.",
        ["xbox series s", "budget console", "game pass", "next gen", "affordable", "under 30000"]
    ),

    # ── SMARTWATCHES (5) ─────────────────────────────────────────────────────
    Product(
        "SW001", "Apple Watch Series 9", "Apple", "Smartwatch", 41900, 4.7,
        {"Chip": "S9 SiP Dual-core", "Display": "41mm Always-on LTPO OLED",
         "Health": "ECG, Blood Oxygen, Temperature, Heart Rate",
         "Battery": "18 hours", "GPS": "Yes (Multi-band)",
         "Connectivity": "LTE + Wi-Fi + Bluetooth 5.3",
         "Water Resistance": "50m", "OS": "watchOS 10"},
        "The Apple Watch Series 9 is the ultimate smartwatch for iPhone users, offering the "
        "most comprehensive health monitoring suite in any wearable. The S9 chip introduces "
        "the new Double Tap gesture — tap your index finger and thumb to control the watch "
        "without touching the screen. ECG monitoring, blood oxygen measurement, skin "
        "temperature tracking, and crash detection work together to provide proactive "
        "health insights. The always-on LTPO OLED display reaches 2000 nits brightness "
        "for outdoor readability. Precision finding uses Ultra-Wideband to locate paired "
        "iPhones with directional arrows. watchOS 10 introduces redesigned apps and Smart "
        "Stack for contextual watch face suggestions. 18 hours battery with fast charging. "
        "The definitive wearable for health-conscious iPhone users.",
        ["apple watch", "ios", "health monitoring", "ecg", "premium smartwatch", "iphone"]
    ),
    Product(
        "SW002", "Samsung Galaxy Watch 6", "Samsung", "Smartwatch", 26999, 4.4,
        {"Chip": "Exynos W930 Dual-core", "Display": "44mm AMOLED Always-on",
         "Health": "BioActive Sensor (ECG, Blood Pressure, Blood Oxygen), Heart Rate",
         "Battery": "40 hours", "GPS": "Yes",
         "Connectivity": "LTE + Wi-Fi + Bluetooth 5.3",
         "Water Resistance": "5ATM + IP68", "OS": "Wear OS 4 + One UI Watch 5"},
        "The Samsung Galaxy Watch 6 is the most capable Android smartwatch, offering health "
        "features that rival the Apple Watch at a more accessible price. The BioActive sensor "
        "uniquely combines ECG, blood pressure monitoring, and body composition analysis in "
        "a single health sensor — a feature not available on Apple Watch. The 40-hour battery "
        "life significantly surpasses the Apple Watch's 18 hours. The AMOLED display is "
        "bright and responsive with a rotating bezel for navigation. Wear OS 4 with Samsung "
        "One UI Watch 5 provides access to Google Play apps including Google Maps, Spotify, "
        "and more. Advanced sleep coaching provides detailed REM, deep, and light sleep "
        "analysis with personalised improvement recommendations. Best Android smartwatch "
        "for Galaxy and Android users who want comprehensive health monitoring.",
        ["samsung", "galaxy watch", "android", "health monitoring", "blood pressure", "ecg"]
    ),
    Product(
        "SW003", "Garmin Fenix 7", "Garmin", "Smartwatch", 61490, 4.6,
        {"Chip": "N/A (Garmin custom)", "Display": "47mm MIP Always-readable",
         "Health": "Pulse Ox (SpO2), Heart Rate, Stress, Body Battery",
         "Battery": "18 days (smartwatch), 57 days (solar charging)",
         "GPS": "Multi-band GPS/GLONASS/Galileo", "Connectivity": "Wi-Fi + Bluetooth + ANT+",
         "Water Resistance": "100m", "OS": "Garmin OS"},
        "The Garmin Fenix 7 is the premier smartwatch for serious athletes, mountaineers, "
        "and outdoor adventurers. The 18-day battery life in smartwatch mode — extending to "
        "57 days with solar charging — eliminates charging anxiety during extended expeditions. "
        "Multi-band GPS with GLONASS and Galileo provides military-grade location accuracy "
        "in dense urban canyons, forests, and mountainous terrain. Built-in topo maps for "
        "over 2000 ski resorts and golf courses enable precision navigation. Training Status "
        "and Body Battery metrics intelligently guide training load and recovery. The MIP "
        "display remains readable in direct sunlight without backlighting. ANT+ connectivity "
        "pairs with power meters, heart rate chest straps, and bike computers. "
        "Waterproof to 100m for open-water swimming. The ultimate smartwatch for athletes "
        "who demand accuracy and durability over traditional smartwatch features.",
        ["garmin", "athlete", "running", "gps", "outdoor", "fitness", "long battery", "adventure"]
    ),
    Product(
        "SW004", "Fitbit Sense 2", "Fitbit", "Smartwatch", 19999, 4.1,
        {"Chip": "N/A (Fitbit custom)", "Display": "1.58\" AMOLED Always-on",
         "Health": "EDA Stress Sensor, ECG, SpO2, Skin Temperature, Heart Rate",
         "Battery": "6 days", "GPS": "Built-in GPS",
         "Connectivity": "Wi-Fi + Bluetooth",
         "Water Resistance": "50m", "OS": "Fitbit OS"},
        "The Fitbit Sense 2 focuses uniquely on mental wellness and stress management "
        "alongside traditional health metrics. The cEDA (continuous Electrodermal Activity) "
        "sensor continuously monitors stress levels through skin conductance, providing "
        "real-time stress notifications and mindfulness prompts. The ECG app detects "
        "irregular heart rhythms. The 6-day battery life balances always-on health "
        "monitoring with practical charging frequency. Google integration (post-Fitbit "
        "acquisition) brings Google Maps and Google Wallet support. The Fitbit Premium "
        "subscription adds advanced insights, sleep profiles, and guided wellness programs. "
        "Compatible with both iOS and Android. The most stress-aware smartwatch available, "
        "ideal for health-conscious professionals managing work-life balance.",
        ["fitbit", "stress management", "health", "wellness", "budget smartwatch", "ecg"]
    ),
    Product(
        "SW005", "boAt Xtend Smartwatch", "boAt", "Smartwatch", 2499, 3.9,
        {"Chip": "N/A", "Display": "1.69\" LCD",
         "Health": "SpO2, Heart Rate, Stress Monitor",
         "Battery": "10 days", "GPS": "No (Phone-dependent)",
         "Connectivity": "Bluetooth 5.0",
         "Water Resistance": "IP68", "OS": "boAt Watch OS"},
        "The boAt Xtend Smartwatch delivers basic fitness tracking and smartwatch functionality "
        "at a budget price of ₹2,499. The 10-day battery life is one of the longest in any "
        "smartwatch, enabling worry-free extended usage. SpO2 (blood oxygen) and heart rate "
        "monitoring provide basic health awareness. The 1.69-inch LCD display shows "
        "notifications, weather, and fitness metrics clearly. Over 150 sports modes track "
        "diverse physical activities. The IP68 water resistance enables use during workouts "
        "and light rain. Alexa built-in enables voice queries and smart home control. "
        "The boAt Xtend does not have built-in GPS — fitness routes are tracked using the "
        "paired smartphone's GPS. An excellent first smartwatch for students and budget "
        "buyers wanting basic health features without spending significantly.",
        ["budget smartwatch", "boat", "basic health", "student", "long battery", "under 3000"]
    ),
]


def get_all_products() -> List[Product]:
    return PRODUCTS


def get_products_by_category(category: str) -> List[Product]:
    return [p for p in PRODUCTS if p.category.lower() == category.lower()]


def get_product_by_id(product_id: str) -> Optional[Product]:
    for p in PRODUCTS:
        if p.product_id == product_id:
            return p
    return None


def get_catalog_as_text(products: Optional[List[Product]] = None) -> str:
    prods = products or PRODUCTS
    return "\n\n---\n\n".join(p.to_text() for p in prods)


def get_catalog_index() -> str:
    """Brief index — product IDs, names, categories, prices only."""
    lines = ["CATALOG INDEX (50 Products)\n"]
    lines.append(f"{'ID':<8} {'Name':<40} {'Category':<20} {'Price (₹)':<12} {'Rating'}")
    lines.append("-" * 90)
    for p in PRODUCTS:
        lines.append(f"{p.product_id:<8} {p.name:<40} {p.category:<20} ₹{p.price_inr:<11,} {p.rating}")
    return "\n".join(lines)


def search_products(keyword: str) -> List[Product]:
    kw = keyword.lower()
    return [
        p for p in PRODUCTS
        if kw in p.name.lower()
        or kw in p.category.lower()
        or kw in p.brand.lower()
        or kw in p.description.lower()
        or any(kw in k.lower() for k in p.keywords)
        or any(kw in v.lower() for v in p.specs.values())
    ]


def filter_products(
    category: Optional[str] = None,
    max_price: Optional[int] = None,
    min_price: Optional[int] = None,
    brand: Optional[str] = None,
    keyword: Optional[str] = None,
) -> List[Product]:
    results = PRODUCTS
    if category:
        results = [p for p in results if category.lower() in p.category.lower()]
    if max_price is not None:
        results = [p for p in results if p.price_inr <= max_price]
    if min_price is not None:
        results = [p for p in results if p.price_inr >= min_price]
    if brand:
        results = [p for p in results if brand.lower() in p.brand.lower()]
    if keyword:
        results = search_products(keyword)
        if category or max_price or min_price or brand:
            kw_ids = {p.product_id for p in results}
            base = filter_products(category=category, max_price=max_price,
                                   min_price=min_price, brand=brand)
            results = [p for p in base if p.product_id in kw_ids]
    return results


def get_chunks(chunk_size: int = 5) -> List[List[Product]]:
    return [PRODUCTS[i:i+chunk_size] for i in range(0, len(PRODUCTS), chunk_size)]


def get_chunk_text(chunk_id: int, chunk_size: int = 5) -> str:
    chunks = get_chunks(chunk_size)
    if chunk_id < 0 or chunk_id >= len(chunks):
        return f"Chunk {chunk_id} does not exist. Valid range: 0 to {len(chunks)-1}"
    products = chunks[chunk_id]
    return f"CHUNK {chunk_id} ({len(products)} products):\n\n" + get_catalog_as_text(products)


if __name__ == "__main__":
    print(f"Total products: {len(PRODUCTS)}")
    print(get_catalog_index())
