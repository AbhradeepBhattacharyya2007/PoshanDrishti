import os, re
from pypdf import PdfReader
from data.states import STATE_STAPLES

def extract_card(file_storage):
    filename = file_storage.filename or "HealthCard.pdf"
    text = "\n".join(p.extract_text() or "" for p in PdfReader(file_storage).pages) if filename.lower().endswith(".pdf") else file_storage.read().decode("utf-8", errors="ignore")
    name_m = re.search(r"Child Name:\s*([A-Za-z\s.]+?)(?=Age|Location|WHO|\n|\(|$)", text, re.I)
    age_m = re.search(r"(\d+)\s*Mos", text, re.I) or re.search(r"(\d+)\s*Months", text, re.I)
    status_m = re.search(r"\b(SAM|MAM|Normal)\b", text, re.I)
    z_m = re.search(r"Z-Score:\s*([+-]?\d+\.?\d*)", text, re.I)
    state = next((st for st in STATE_STAPLES if st.lower() in text.lower()), "India")
    return {
        "name": name_m.group(1).strip() if name_m else os.path.splitext(filename)[0],
        "age": age_m.group(1) if age_m else "24",
        "status": status_m.group(1).upper() if status_m else "MAM",
        "zScore": z_m.group(1) if z_m else "-2.1",
        "state": state
    }