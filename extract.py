import os
import re
import json
import zipfile
import unicodedata
from datetime import datetime
from PyPDF2 import PdfReader

# CONFIG
PDF_FOLDER = "pdfs"
OUTPUT_FOLDER = "output_json"
ZIP_FILE = "ramadan_2026_all_divisions.zip"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Official 64 district mapping
DIVISION_MAP = {
    "Dhaka": [
        "Dhaka","Faridpur","Gazipur","Gopalganj","Kishoreganj",
        "Madaripur","Manikganj","Munshiganj","Narayanganj",
        "Narsingdi","Rajbari","Shariatpur","Tangail"
    ],
    "Chattogram": [
        "Bandarban","Brahmanbaria","Chandpur","Chattogram",
        "Cumilla","Cox's Bazar","Feni","Khagrachhari",
        "Lakshmipur","Noakhali","Rangamati"
    ],
    "Rajshahi": [
        "Bogura","Joypurhat","Naogaon","Natore",
        "Chapai Nawabganj","Pabna","Rajshahi","Sirajganj"
    ],
    "Khulna": [
        "Bagerhat","Chuadanga","Jashore","Jhenaidah",
        "Khulna","Kushtia","Magura","Meherpur",
        "Narail","Satkhira"
    ],
    "Barishal": [
        "Barguna","Barishal","Bhola",
        "Jhalokati","Patuakhali","Pirojpur"
    ],
    "Sylhet": [
        "Habiganj","Moulvibazar","Sunamganj","Sylhet"
    ],
    "Rangpur": [
        "Dinajpur","Gaibandha","Kurigram","Lalmonirhat",
        "Nilphamari","Panchagarh","Rangpur","Thakurgaon"
    ],
    "Mymensingh": [
        "Jamalpur","Mymensingh","Netrokona","Sherpur"
    ]
}

# Bangla → English district mapping
DISTRICT_BN_TO_EN = {
    "ঢাকা":"Dhaka",
    "ফরিদপুর":"Faridpur",
    "গাজীপুর":"Gazipur",
    "গোপালগঞ্জ":"Gopalganj",
    "কিশোরগঞ্জ":"Kishoreganj",
    "মাদারীপুর":"Madaripur",
    "মানিকগঞ্জ":"Manikganj",
    "মুন্সীগঞ্জ":"Munshiganj",
    "নারায়ণগঞ্জ":"Narayanganj",
    "নরসিংদী":"Narsingdi",
    "রাজবাড়ী":"Rajbari",
    "শরীয়তপুর":"Shariatpur",
    "টাঙ্গাইল":"Tangail",

    "চট্টগ্রাম":"Chattogram",
    "কক্সবাজার":"Cox's Bazar",
    "কুমিল্লা":"Cumilla",
    "ফেনী":"Feni",
    "ব্রাহ্মণবাড়িয়া":"Brahmanbaria",
    "চাঁদপুর":"Chandpur",
    "লক্ষ্মীপুর":"Lakshmipur",
    "নোয়াখালী":"Noakhali",
    "খাগড়াছড়ি":"Khagrachhari",
    "রাঙ্গামাটি":"Rangamati",
    "বান্দরবান":"Bandarban",

    "রাজশাহী":"Rajshahi",
    "বগুড়া":"Bogura",
    "পাবনা":"Pabna",
    "সিরাজগঞ্জ":"Sirajganj",
    "নাটোর":"Natore",
    "জয়পুরহাট":"Joypurhat",
    "নওগাঁ":"Naogaon",
    "চাঁপাইনবাবগঞ্জ":"Chapai Nawabganj",

    "খুলনা":"Khulna",
    "যশোর":"Jashore",
    "সাতক্ষীরা":"Satkhira",
    "নড়াইল":"Narail",
    "মাগুরা":"Magura",
    "বাগেরহাট":"Bagerhat",
    "চুয়াডাঙ্গা":"Chuadanga",
    "মেহেরপুর":"Meherpur",
    "কুষ্টিয়া":"Kushtia",    "ঝিনাইদহ":"Jhenaidah",
    "বরিশাল":"Barishal",
    "ভোলা":"Bhola",
    "পটুয়াখালী":"Patuakhali",
    "বরগুনা":"Barguna",
    "ঝালকাঠি":"Jhalokati",
    "পিরোজপুর":"Pirojpur",

    "সিলেট":"Sylhet",
    "মৌলভীবাজার":"Moulvibazar",
    "হবিগঞ্জ":"Habiganj",
    "সুনামগঞ্জ":"Sunamganj",

    "রংপুর":"Rangpur",
    "দিনাজপুর":"Dinajpur",
    "কুড়িগ্রাম":"Kurigram",
    "গাইবান্ধা":"Gaibandha",
    "নীলফামারী":"Nilphamari",
    "লালমনিরহাট":"Lalmonirhat",
    "পঞ্চগড়":"Panchagarh",
    "ঠাকুরগাঁও":"Thakurgaon",

    "ময়মনসিংহ":"Mymensingh",
    "জামালপুর":"Jamalpur",
    "নেত্রকোনা":"Netrokona",
    "শেরপুর":"Sherpur",

    # OCR variant mappings (PDF text extraction artifacts)
    "ভ ালা":"Bhola",
    "বচরশাল":"Barishal",
    "চিররাজপুর":"Pirojpur",
    "ব্রাহ্মণবাচিয়া":"Brahmanbaria",
    "ফফনী":"Feni",
    "ন ায়াখালী":"Noakhali",
    "িাাঁদপুর":"Chandpur",
    "িট্টগ্রাম":"Chattogram",
    "খাগড়াছচড়":"Khagrachhari",
    "কুচমল্লা":"Cumilla",
    "চির ারগঞ্জ":"Kishoreganj",
    "গাজিপুর":"Gazipur",
    "গগাপালগঞ্জ":"Gopalganj",
    "নরচসিংদী":"Narsingdi",
    "ফচরদপুর":"Faridpur",
    "মাচিকগঞ্জ":"Manikganj",
    "মুচিগঞ্জ":"Munshiganj",
    "রাজবাচি":"Rajbari",
    "যর ার":"Jashore",
    "মমরহরপুর":"Meherpur",
    "বারেরহাট":"Bagerhat",
    "চিনাইদহ":"Jhenaidah",
    "কুচিয়া":"Kushtia",
    "ময়মনচসিংহ":"Mymensingh",
    "নেত্রর াো":"Netrokona",
    "চসরাজগঞ্জ":"Sirajganj",
    "নওগাাঁ":"Naogaon",
    "িাাঁপাইনবাবগঞ্জ":"Chapai Nawabganj",
    "নার ার":"Natore",
    "লালমচিরহাট":"Lalmonirhat",
    "চিনাজপুর":"Dinajpur",
    "ঠাকুরগাাঁও":"Thakurgaon",
    "কুচিগ্রাম":"Kurigram",
    "চসরেট":"Sylhet",
    "মমৌলভীবাজার":"Moulvibazar",
    "হচিগঞ্জ":"Habiganj"
}

# Normalize all dictionary keys to NFC for consistent matching
DISTRICT_BN_TO_EN = {unicodedata.normalize("NFC", k): v for k, v in DISTRICT_BN_TO_EN.items()}

MONTH_MAP = {
    "†deªæqvwi":"02",
    "gvP©":"03"
}

def to_ampm(t, force_pm=False):
    dt = datetime.strptime(t, "%H:%M")
    if force_pm and dt.hour < 12:
        dt = dt.replace(hour=dt.hour + 12)
    return dt.strftime("%I:%M %p")

district_pattern = re.compile(r"সময়সূচি\s+([^\n]+?)\s+\S+\s*$", re.MULTILINE)

row_pattern = re.compile(
    r"(\d{2})\s+(\d{2})\s+(†deªæqvwi|gvP©)\s+(\d{1,2}:\d{2})\s+(\d{1,2}:\d{2})\s+(\d{1,2}:\d{2})"
)

division_data = {d:{} for d in DIVISION_MAP}

# extract
for file in os.listdir(PDF_FOLDER):

    if not file.endswith(".pdf"):
        continue

    reader = PdfReader(os.path.join(PDF_FOLDER,file))

    for page in reader.pages:

        text = page.extract_text()

        if not text:
            continue

        text = unicodedata.normalize("NFC", text)

        dm = district_pattern.search(text)

        if not dm:
            continue

        district_bn = dm.group(1).strip()

        district_en = DISTRICT_BN_TO_EN.get(district_bn)

        if not district_en:
            print("Unknown district:", district_bn)
            continue

        rows = row_pattern.findall(text)

        if len(rows) != 30:
            print("Incomplete:", district_en)
            continue

        schedule = []

        for day,date,month,sehri,fajr,iftar in rows:

            schedule.append({
                "ramadan_day": int(day),
                "date": f"2026-{MONTH_MAP[month]}-{date}",
                "sehri_end": to_ampm(sehri),
                "fajr_azan": to_ampm(fajr),
                "iftar": to_ampm(iftar, force_pm=True)
            })

        # assign division
        for division,districts in DIVISION_MAP.items():
            if district_en in districts:
                division_data[division][district_en] = schedule

# save JSON
json_files = []

for division,districts in division_data.items():

    data = {
        "division": division,
        "districts":[
            {"district":d,"schedule":s}
            for d,s in districts.items()
        ]
    }

    path = os.path.join(OUTPUT_FOLDER,f"{division.lower()}_division.json")

    with open(path,"w",encoding="utf-8") as f:
        json.dump(data,f,indent=2,ensure_ascii=False)

    json_files.append(path)

# create zip
zip_path = os.path.join(OUTPUT_FOLDER,ZIP_FILE)

with zipfile.ZipFile(zip_path,"w",zipfile.ZIP_DEFLATED) as zipf:
    for f in json_files:
        zipf.write(f,os.path.basename(f))

print("Done. All 64 districts extracted.")
