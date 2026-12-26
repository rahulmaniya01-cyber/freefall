# ===== ભાગ 2/7: ફોટા લાઇબ્રેરી (ઓરીજનલ) અને ચેનલ બ્રાન્ડ =====
assert "put" in globals(), "પહેલા ભાગ 1 Run કરો."

BRAND = BASE/"brand"
BRAND.mkdir(exist_ok=True)

ORIG = {
"aadhaar_card": ("आधार कार्ड", "sample Aadhaar card front side with fake data", "Google Images: Aadhaar card sample XXXX", "need"),
"co_address": ("आधार का पता (पिछला भाग)", "back side of an Aadhaar card showing address lines and QR code", "Aadhaar card back side sample", "need"),
"pan_card": ("पैन कार्ड", "sample PAN card with fake data", "PAN card sample specimen", "need"),
"voter_id": ("वोटर आईडी", "sample voter ID EPIC card with fake data", "voter ID card sample", "need"),
"passport": ("पासपोर्ट", "Indian passport cover", "Indian passport cover", "need"),
"driving_licence": ("ड्राइविंग लाइसेंस", "sample Indian driving licence card", "driving licence card sample India", "need"),
"ration_card": ("राशन कार्ड", "sample ration card", "ration card sample India", "need"),
"bank_passbook": ("बैंक पासबुक", "bank passbook with account details page", "bank passbook sample", "need"),
"electricity_bill": ("बिजली का बिल", "sample electricity bill paper", "electricity bill sample India", "need"),
"birth_certificate": ("जन्म प्रमाणपत्र", "sample birth certificate document", "birth certificate sample India", "need"),
"marriage_certificate": ("विवाह प्रमाणपत्र", "sample marriage certificate document", "marriage certificate sample India", "need"),
"gazette": ("राजपत्र (गज़ट)", "Gazette of India notification page", "Gazette of India name change notification", "need"),
"affidavit": ("शपथपत्र", "affidavit on stamp paper", "affidavit stamp paper sample", "need"),
"app_screen": ("आधार ऐप", "screenshot of the Aadhaar mobile app home screen", "તમારા ફોનમાં Aadhaar ઍપ ખોલી સ્ક્રીનશોટ લો", "need"),
"phone_number": ("मोबाइल नंबर", "person using a smartphone to update a mobile number, or a phone with a number keypad", "update mobile number smartphone", "need"),
"otp_face": ("ओटीपी और चेहरा", "smartphone showing an OTP message or a face scan authentication", "Aadhaar face authentication screenshot", "need"),
"center": ("आधार केंद्र", "Aadhaar enrolment centre counter with operator, computer and fingerprint scanner", "Aadhaar seva kendra counter", "need"),
"docs_original": ("मूल दस्तावेज़", "person handing a folder of documents to an operator at a counter", "submitting documents at a counter", "need"),
"appointment": ("अपॉइंटमेंट", "screenshot of an appointment booking page or a calendar booking on a phone", "UIDAI appointment booking screenshot", "need"),
"new_home": ("नया घर", "newly married Indian couple at the door of their new home", "newly married couple new home India", "need"),
"baby_aadhaar": ("बच्चे का आधार", "blue Baal Aadhaar card or a baby with an Aadhaar card", "Baal Aadhaar blue card", "need"),
"parents_child": ("माता-पिता और बच्चा", "parents with a young child at a government service counter", "parents with child at counter India", "need"),
"child_biometric": ("बच्चे का बायोमेट्रिक", "child's fingerprint or iris scan on a biometric scanner", "child biometric fingerprint scan", "need"),
"slip_urn": ("पावती पर्ची", "acknowledgement slip with a URN number", "Aadhaar update acknowledgement slip", "need"),
"status_check": ("स्थिति देखें", "screenshot of an application status check page", "Aadhaar update status screenshot", "need"),
"scam_warning": ("सावधान रहें", "OTP fraud warning, smartphone with OTP and a caution sign", "OTP fraud alert", "need"),
"pan_form": ("पैन आवेदन फ़ॉर्म", "PAN application form 93 or 49A sample, or Protean application page screenshot", "PAN application form sample", "need"),
"portal_site": ("आयकर पोर्टल", "screenshot of the incometax.gov.in e-filing portal home page with Quick Links", "incometax.gov.in નો સ્ક્રીનશોટ", "need"),
"e_pan_pdf": ("ई-पैन PDF", "sample e-PAN PDF document", "e-PAN sample", "need"),
"digilocker": ("डिजिलॉकर", "DigiLocker app or website screenshot", "DigiLocker screenshot", "need"),
"receipt_warning": ("रसीद ज़रूर लें", "payment receipt being handed over with cash", "payment receipt cash", "opt"),
"app_services": ("ऐप की सर्विसेज़", "Aadhaar app services menu screenshot", "Aadhaar app services menu", "opt"),
"hof_family": ("परिवार का सदस्य", "Aadhaar app address update with family member screen", "Aadhaar address update family member", "opt"),
"aadhaar_otp": ("आधार ओटीपी", "OTP SMS message on a phone", "OTP SMS screenshot", "opt"),
"pan_inoperative": ("निष्क्रिय पैन", "inoperative PAN status message screenshot", "PAN inoperative message", "opt"),
"pan_correction": ("पैन में सुधार", "PAN change or correction request page screenshot", "PAN change request form", "opt"),
"minor_pan": ("बच्चे का पैन", "parent with a child and a form", "parent child form", "opt"),
"pan_aadhaar_link": ("पैन-आधार लिंक", "Link Aadhaar page screenshot on incometax.gov.in", "Link Aadhaar incometax screenshot", "opt"),
"docs_overview": ("ज़रूरी दस्तावेज़", "", "", "comp"),
"id_proofs": ("पहचान के प्रमाण", "", "", "comp"),
"address_proofs": ("पते के प्रमाण", "", "", "comp"),
"name_change": ("नाम बदलना", "", "", "comp"),
"fee_75": ("फीस 75 रुपये", "", "", "auto"),
"fee_125": ("फीस 125 रुपये", "", "", "auto"),
"fee_pan": ("फीस 107 रुपये", "", "", "auto"),
"fee_1000": ("फीस 1000 रुपये", "", "", "auto")}

COMPOSITES = {
"id_proofs": [("aadhaar_card", "आधार"), ("pan_card", "पैन कार्ड"), ("voter_id", "वोटर आईडी"), ("passport", "पासपोर्ट"), ("driving_licence", "लाइसेंस")],
"address_proofs": [("bank_passbook", "पासबुक"), ("ration_card", "राशन कार्ड"), ("electricity_bill", "बिजली बिल")],
"docs_overview": [("aadhaar_card", "पहचान"), ("electricity_bill", "पता"), ("birth_certificate", "जन्मतारीख"), ("marriage_certificate", "रिश्ता")],
"name_change": [("aadhaar_card", "आधार"), ("affidavit", "शपथपत्र")],
"pan_aadhaar_link": [("pan_card", "पैन"), ("aadhaar_card", "आधार")]}
ALIASES = {"app_services": ["app_screen"], "hof_family": ["app_screen"], "aadhaar_otp": ["otp_face"],
           "pan_inoperative": ["pan_card"], "pan_correction": ["pan_card"], "minor_pan": ["parents_child"]}

def find_asset(folder, key):
    for e in ("png", "jpg", "jpeg", "webp"):
        p = folder/f"{key}.{e}"
        if p.exists():
            return p
    return None

def _load(folder, key):
    p = find_asset(folder, key)
    try:
        return Image.open(p).convert("RGB") if p else None
    except Exception:
        return None

def collage(parts):
    n = len(parts)
    cols = 1 if n == 1 else (2 if n <= 4 else 3)
    rows = (n + cols - 1) // cols
    W_, H_ = 900, 640
    cw, ch = W_ // cols, H_ // rows
    out = Image.new("RGB", (W_, H_), (255, 255, 255))
    d = ImageDraw.Draw(out)
    for i, (im, lab) in enumerate(parts):
        x, y = (i % cols) * cw, (i // cols) * ch
        capH = 46 if lab else 0
        t = im.copy()
        t.thumbnail((cw - 24, ch - 24 - capH), Image.LANCZOS)
        ox = x + (cw - t.width) // 2
        oy = y + 10 + ((ch - 20 - capH) - t.height) // 2
        out.paste(t, (ox, oy))
        d.rectangle((ox - 1, oy - 1, ox + t.width, oy + t.height), outline=(180, 180, 195), width=2)
        if lab:
            put(d, x + cw / 2, y + ch - 14, lab, 30, (40, 30, 70), center=True)
    return out

def get_photo(key, _seen=()):
    im = _load(LIB, key)
    if im is not None:
        return im
    for k in ALIASES.get(key, []):
        if k not in _seen:
            sub = get_photo(k, _seen + (key,))
            if sub is not None:
                return sub
    parts = []
    for k, lab in COMPOSITES.get(key, []):
        if k not in _seen:
            sub = get_photo(k, _seen + (key,))
            if sub is not None:
                parts.append((sub, lab))
    return collage(parts) if parts else None

def placeholder(label):
    im = Image.new("RGB", (900, 640), (238, 244, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 40, 860, 600), 40, fill=(255, 255, 255), outline=(70, 130, 235), width=8)
    lines = wrap(label, 96, 740)[:3]
    y0 = 320 - (len(lines) - 1) * 58
    for i, l in enumerate(lines):
        put(d, 450, y0 + 34 + i * 116, l, 96, (35, 30, 100), center=True)
    return im

def circle_crop(im, dm):
    s = min(im.size)
    l, t = (im.width - s) // 2, (im.height - s) // 2
    im = im.crop((l, t, l + s, t + s)).resize((dm * 2, dm * 2), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (dm * 2, dm * 2), 0)
    ImageDraw.Draw(m).ellipse((0, 0, dm * 2 - 1, dm * 2 - 1), fill=255)
    im.putalpha(m)
    return im.resize((dm, dm), Image.LANCZOS)

def fallback_logo(dm):
    im = Image.new("RGBA", (dm, dm), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, dm - 1, dm - 1), fill=(255, 140, 66, 255))
    put(d, dm / 2, dm * 0.64, "NC", int(dm * 0.42), (255, 255, 255), 4, center=True)
    return im

def get_logo():
    return _load(BRAND, "logo")

def get_banner():
    return _load(BRAND, "banner")

print("✅ ભાગ 2 તૈયાર")