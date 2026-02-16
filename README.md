# Ramadan 2026 Sehri & Iftar Timetable — Bangladesh 🇧🇩

Structured JSON dataset of **Sehri (সাহরী)** and **Iftar (ইফতার)** times for all **64 districts** of Bangladesh during **Ramadan 1447 Hijri / 2026 CE**.

Extracted from official Islamic Foundation Bangladesh PDF schedules using Python + PyPDF2.

## Data Structure

```
output_json/
├── barishal_division.json      (6 districts)
├── chattogram_division.json    (11 districts)
├── dhaka_division.json         (13 districts)
├── khulna_division.json        (10 districts)
├── mymensingh_division.json    (4 districts)
├── rajshahi_division.json      (8 districts)
├── rangpur_division.json       (8 districts)
├── sylhet_division.json        (4 districts)
└── ramadan_2026_all_divisions.zip
```

Each JSON file contains:

```json
{
  "division": "Dhaka",
  "districts": [
    {
      "district": "Dhaka",
      "schedule": [
        {
          "ramadan_day": 1,
          "date": "2026-02-19",
          "sehri_end": "05:12 AM",
          "fajr_azan": "05:15 AM",
          "iftar": "05:58 PM"
        }
      ]
    }
  ]
}
```

## Coverage

| Division | Districts |
|---|---|
| Barishal | Barguna, Barishal, Bhola, Jhalokati, Patuakhali, Pirojpur |
| Chattogram | Bandarban, Brahmanbaria, Chandpur, Chattogram, Cox's Bazar, Cumilla, Feni, Khagrachhari, Lakshmipur, Noakhali, Rangamati |
| Dhaka | Dhaka, Faridpur, Gazipur, Gopalganj, Kishoreganj, Madaripur, Manikganj, Munshiganj, Narayanganj, Narsingdi, Rajbari, Shariatpur, Tangail |
| Khulna | Bagerhat, Chuadanga, Jashore, Jhenaidah, Khulna, Kushtia, Magura, Meherpur, Narail, Satkhira |
| Mymensingh | Jamalpur, Mymensingh, Netrokona, Sherpur |
| Rajshahi | Bogura, Chapai Nawabganj, Joypurhat, Naogaon, Natore, Pabna, Rajshahi, Sirajganj |
| Rangpur | Dinajpur, Gaibandha, Kurigram, Lalmonirhat, Nilphamari, Panchagarh, Rangpur, Thakurgaon |
| Sylhet | Habiganj, Moulvibazar, Sunamganj, Sylhet |

## Usage

### Re-extract from PDFs

```bash
pip install PyPDF2
python extract.py
```

Place the source PDF files in the `pdfs/` folder (one per division) before running.

### Use the JSON data

```python
import json

with open("output_json/dhaka_division.json") as f:
    data = json.load(f)

for district in data["districts"]:
    day1 = district["schedule"][0]
    print(f"{district['district']}: Sehri {day1['sehri_end']}, Iftar {day1['iftar']}")
```

## Source

[Islamic Foundation Bangladesh](https://www.islamicfoundation.gov.bd) — Official Ramadan 1447 Hijri timetable.

## License

MIT

## Author

[@anbuinfosec](https://github.com/anbuinfosec)
