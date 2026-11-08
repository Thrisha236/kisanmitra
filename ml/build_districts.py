"""Build models/districts.json: official district names per state, each with a map point.

Names come from government pages (read 2026-11-08):
  Telangana  - https://www.telangana.gov.in/about/districts/  (33 districts)
  Karnataka  - https://karnataka.gov.in/district/en            (31 districts)
Andhra Pradesh: no official page could be read; the 28 names are from Wikipedia
(https://en.wikipedia.org/wiki/List_of_districts_of_Andhra_Pradesh) and MUST be checked by the owner.

The map point is the place service's match for the district name (usually the district headquarters),
used only to look up weather. Run once; the app reads the saved file and never calls this at runtime.
Usage: python ml/build_districts.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.app.weather import _lookup  # noqa: E402

# (name shown to the farmer, name to search for if different)
DISTRICTS = {
    "Telangana": {
        "source": "https://www.telangana.gov.in/about/districts/", "verified": True,
        "names": ["Adilabad", "Bhadradri Kothagudem|Kothagudem", "Hanumakonda", "Hyderabad", "Jagtial", "Jangaon",
                  "Jayashankar Bhupalpally|Bhupalpally", "Jogulamba Gadwal|Gadwal", "Kamareddy|Kamareddi@Kamareddy", "Karimnagar", "Khammam",
                  "Kumuram Bheem|Asifabad", "Mahabubabad|Mahbubabad", "Mahabubnagar|Mahbubnagar", "Mancherial", "Medak", "Medchal-Malkajgiri|Medchal",
                  "Mulugu", "Nagarkurnool|Nagar Karnul@Nagarkurnool", "Nalgonda", "Narayanpet", "Nirmal", "Nizamabad", "Peddapalli",
                  "Rajanna Sircilla|Sirsilla@Sircilla", "Rangareddy|Shamshabad", "Sangareddy|Sangareddi@Sangareddy", "Siddipet", "Suryapet", "Vikarabad",
                  "Wanaparthy", "Warangal", "Yadadri Bhuvanagiri|Bhongir"],
    },
    "Andhra Pradesh": {
        "source": "https://en.wikipedia.org/wiki/List_of_districts_of_Andhra_Pradesh", "verified": False,
        "names": ["Alluri Sitharama Raju|Paderu", "Anakapalli|Anakapalle", "Ananthapuramu|Anantapur", "Annamayya|Rayachoti", "Bapatla",
                  "Chittoor", "East Godavari|Rajahmundry", "Eluru", "Guntur", "Kakinada", "Konaseema|Amalapuram",
                  "Krishna|Machilipatnam@Kistna", "Kurnool", "Markapuram", "Nandyal", "NTR|Vijayawada", "Palnadu|Narasaraopet",
                  "Parvathipuram Manyam|Salur@Parvathipuram Manyam", "Polavaram|Polavaram@Eluru", "Prakasam|Ongole", "Nellore",
                  "Sri Sathya Sai|Puttaparthi", "Srikakulam", "Tirupati", "Visakhapatnam", "Vizianagaram",
                  "West Godavari|Bhimavaram@West G", "YSR Kadapa|Kadapa"],
    },
    "Karnataka": {
        "source": "https://karnataka.gov.in/district/en", "verified": True,
        "names": ["Bagalkot", "Ballari", "Belagavi", "Bengaluru Rural|Doddaballapura", "Bengaluru Urban|Bengaluru", "Bidar",
                  "Chamarajanagar", "Chikkaballapura|Chintamani@Chikballapur", "Chikkamagaluru", "Chitradurga", "Dakshina Kannada|Mangaluru",
                  "Davanagere|Davangere", "Dharwad", "Gadag", "Hassan", "Haveri", "Kalaburagi", "Kodagu|Madikeri@Coorg", "Kolar", "Koppal",
                  "Mandya", "Mysuru", "Raichur", "Ramanagara|Channapatna@Ramanagara", "Shivamogga", "Tumakuru", "Udupi", "Uttara Kannada|Karwar",
                  "Vijayanagara|Hosapete@Vijayanagar", "Vijayapura", "Yadgir"],
    },
}


def find(search: str, state: str, hint: str = "") -> dict | None:
    """First match in the state; with a hint, the match must also sit in a district whose name contains the hint."""
    for p in _lookup(search.lower()):
        if p["admin1"] == state and hint.lower() in (p["admin2"] or "").lower():
            return p
    return None


out, missing = {}, []
for state, info in DISTRICTS.items():
    rows = []
    for entry in info["names"]:
        shown, _, rest = entry.partition("|")
        search, _, hint = rest.partition("@")  # "Shown|search words@district hint"
        p = find(search, state, hint) if search else find(shown, state)
        if not p:
            missing.append(f"{state}: {shown}")
            continue
        rows.append({"name": shown, "lat": round(p["lat"], 3), "lon": round(p["lon"], 3), "matched": p["name"]})
    out[state] = {"verified": info["verified"], "source": info["source"], "districts": rows}
    print(f"{state}: {len(rows)} of {len(info['names'])} placed")

(ROOT / "models" / "districts.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print("not found:", missing or "none")
