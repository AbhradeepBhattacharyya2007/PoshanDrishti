STATE_STAPLES = {
    "Karnataka": "Ragi (Finger Millet), Jowar & Drumstick Leaves",
    "Tamil Nadu": "Kambu (Pearl Millet), Parboiled Rice & Moringa",
    "Kerala": "Red/Parboiled Rice, Coconut & Banana/Jackfruit",
    "Andhra Pradesh": "Jowar, Rice & Gongura/Drumstick Leaves",
    "Telangana": "Jowar, Bajra & Red Gram Dal",
    "Punjab": "Whole Wheat, Makki (Corn) & Mustard Greens",
    "Haryana": "Bajra, Whole Wheat & Chana Dal",
    "Himachal Pradesh": "Maize, Red Rice, Rajma & Buckwheat",
    "Uttarakhand": "Mandua (Ragi), Jhangora & Bhatt Dal",
    "Jammu and Kashmir": "Rice, Maize, Rajma & Haak Greens",
    "Ladakh": "Barley (Tsampa), Wheat & Dried Apricot/Peas",
    "Uttar Pradesh": "Wheat, Bajra, Sattu & Arhar Dal",
    "Delhi": "Wheat, Sattu & Seasonal Greens",
    "Rajasthan": "Bajra, Moth Dal, Guar & Sattu",
    "Gujarat": "Bajra, Jowar, Moong & Methi",
    "Maharashtra": "Jowar, Bajra, Groundnut & Matki",
    "Madhya Pradesh": "Wheat, Jowar, Chana & Kodo Millet",
    "Chhattisgarh": "Rice, Kodo-Kutki Millet & Bhaji Greens",
    "West Bengal": "Parboiled Rice, Masoor Dal & Pumpkin/Greens",
    "Bihar": "Sattu (Roasted Gram), Rice, Wheat & Masoor Dal",
    "Jharkhand": "Ragi (Marua), Rice & Horse Gram",
    "Odisha": "Parboiled Rice, Mandia (Ragi) & Drumstick",
    "Assam": "Joha/Parboiled Rice, Black Gram & Greens",
    "Arunachal Pradesh": "Rice, Maize, Millet & Local Greens",
    "Sikkim": "Finger Millet (Kodo), Buckwheat & Soybeans",
}

STATE_ZONES = {
    "Karnataka": "South", "Tamil Nadu": "South", "Kerala": "South", "Andhra Pradesh": "South", "Telangana": "South",
    "Maharashtra": "West", "Gujarat": "West", "Rajasthan": "West", "Madhya Pradesh": "Central", "Chhattisgarh": "Central",
    "Uttar Pradesh": "North", "Punjab": "North", "Haryana": "North", "Himachal Pradesh": "North",
    "Uttarakhand": "North", "Jammu and Kashmir": "North", "Ladakh": "North", "Delhi": "North",
    "Bihar": "East", "Jharkhand": "East", "West Bengal": "East", "Odisha": "East",
    "Assam": "North-East", "Sikkim": "North-East", "Arunachal Pradesh": "North-East",
}

ALIASES = {
    "NCT": "Delhi", "National Capital Territory of Delhi": "Delhi", "Orissa": "Odisha",
    "Jammu & Kashmir": "Jammu and Kashmir", "Uttaranchal": "Uttarakhand", "Pondicherry": "Puducherry"
}

STATE_GEO = {k: dict(lat=v[0], lon=v[1], normal=v[2], mam=v[3], sam=v[4], thr=v[5], awcs=v[6], scheme=v[7]) for k, v in {
    "Ladakh": (34.2, 77.6, 85.4, 11.8, 2.8, 92.1, 1140, "Barley & Apricot Poshan"),
    "Jammu and Kashmir": (33.8, 75.0, 84.1, 12.9, 3.0, 91.5, 28599, "Rajma-Haak Winter Drive"),
    "Himachal Pradesh": (31.9, 77.2, 86.9, 10.9, 2.2, 95.6, 18925, "Himalayan Millet THR"),
    "Punjab": (30.9, 75.5, 86.4, 11.2, 2.4, 95.2, 27314, "Suposhit Punjab"),
    "Uttarakhand": (30.1, 79.2, 84.8, 12.4, 2.8, 93.4, 20067, "Mandua-Jhangora Poshan"),
    "Haryana": (29.1, 76.1, 85.1, 12.1, 2.8, 94.1, 25962, "Panjiri & Fortified Milk"),
    "Delhi": (28.6, 77.2, 82.0, 14.5, 3.5, 92.0, 10900, "Delhi Poshan Mission"),
    "Rajasthan": (26.9, 73.8, 78.4, 16.9, 4.7, 89.0, 62010, "Poshan Vatika & Bajra Mix"),
    "Uttar Pradesh": (26.8, 80.9, 77.9, 17.2, 4.9, 88.4, 189796, "Sambhav Abhiyaan"),
    "Bihar": (25.6, 85.1, 76.5, 18.1, 5.4, 87.6, 114989, "Annaprashan & Sattu"),
    "Sikkim": (27.5, 88.5, 87.2, 10.6, 2.2, 96.1, 1308, "Organic Millet Poshan"),
    "Assam": (26.2, 92.9, 80.8, 15.1, 4.1, 91.0, 62153, "Poshan Vatika"),
    "Arunachal Pradesh": (28.2, 94.7, 83.5, 13.4, 3.1, 91.8, 6225, "Indigenous Millet Mission"),
    "West Bengal": (22.9, 87.9, 82.0, 14.5, 3.5, 92.8, 119481, "Egg-Fortified Hot Meals"),
    "Jharkhand": (23.6, 85.3, 77.2, 17.6, 5.2, 88.9, 38432, "Samar Campaign & Ragi THR"),
    "Gujarat": (22.3, 71.2, 80.1, 15.6, 4.3, 93.1, 53029, "Bal Shakti Premix"),
    "Madhya Pradesh": (23.5, 78.0, 78.8, 16.4, 4.8, 90.5, 97135, "Dastak & Bal Sanjeevani"),
    "Chhattisgarh": (21.3, 81.9, 80.5, 15.3, 4.2, 91.8, 52474, "Mukhyamantri Suposhan"),
    "Odisha": (20.5, 84.4, 81.9, 14.3, 3.8, 94.0, 74154, "Mandia Laddu & Mamata"),
    "Maharashtra": (19.4, 76.0, 81.5, 14.8, 3.7, 91.2, 110219, "Rajmata Jijau Mission"),
    "Telangana": (17.9, 79.2, 83.4, 13.5, 3.1, 93.7, 35700, "Balamrutham"),
    "Andhra Pradesh": (15.9, 79.7, 84.0, 13.0, 3.0, 94.2, 55607, "Sampoorna Poshana"),
    "Karnataka": (14.7, 75.7, 84.2, 13.1, 2.7, 94.5, 65911, "Ksheera Bhagya & Millet THR"),
    "Kerala": (10.4, 76.3, 89.1, 9.2, 1.7, 97.4, 33115, "Amrutham Nutrimix"),
    "Tamil Nadu": (11.1, 78.7, 87.6, 10.4, 2.0, 96.8, 54439, "Puratchi Thalaivar Meal"),
}.items()}

_EXTRA = {
    "Goa": (15.3, 74.0, "West", "Parboiled Rice, Ragi & Coconut", 88.0, 9.8, 1.9, 96.0, 1262, "Goa Bal Poshan"),
    "Chandigarh": (30.7, 76.8, "North", "Whole Wheat, Sattu & Dal", 86.0, 11.0, 2.4, 95.0, 450, "Chandigarh Poshan Mission"),
    "Puducherry": (11.9, 79.8, "South", "Rice, Ragi & Local Greens", 87.0, 10.6, 2.2, 96.0, 855, "Puducherry Noon Meal"),
    "Andaman and Nicobar Islands": (11.7, 92.7, "South", "Rice, Coconut & Pulses", 84.5, 12.6, 2.9, 90.5, 720, "Island Poshan Outreach"),
    "Lakshadweep": (10.6, 72.6, "South", "Rice, Coconut & Local Pulses", 86.5, 11.2, 2.3, 94.0, 107, "Lakshadweep Fish-Coconut Poshan"),
    "Dadra and Nagar Haveli and Daman and Diu": (20.4, 72.9, "West", "Rice, Jowar & Nagli (Ragi)", 79.5, 15.8, 4.7, 90.0, 302, "DNH&DD Poshan Abhiyaan"),
    "Manipur": (24.8, 93.9, "North-East", "Rice, Black/Red Dal & Local Greens", 82.8, 13.9, 3.3, 90.5, 11510, "Manipur Poshan Vatika"),
    "Meghalaya": (25.5, 91.4, "North-East", "Red Rice, Maize & Soybeans", 78.0, 16.5, 5.5, 88.0, 5896, "Meghalaya Early Years Mission"),
    "Mizoram": (23.2, 92.9, "North-East", "Rice, Maize & Pumpkin/Mustard Leaves", 85.5, 11.8, 2.7, 94.0, 2244, "Mizoram Poshan Drive"),
    "Nagaland": (26.1, 94.5, "North-East", "Rice, Millet, Soybeans & Local Greens", 80.5, 14.9, 4.6, 89.5, 3980, "Nagaland Millet Mission"),
    "Tripura": (23.8, 91.5, "North-East", "Rice, Moong Dal & Seasonal Vegetables", 79.0, 16.2, 4.8, 90.0, 4983, "Tripura Poshan Vatika"),
}
for _n, (_la, _lo, _z, _st, *_m) in _EXTRA.items():
    STATE_GEO[_n] = dict(lat=_la, lon=_lo, normal=_m[0], mam=_m[1], sam=_m[2], thr=_m[3], awcs=_m[4], scheme=_m[5])
    STATE_ZONES.setdefault(_n, _z)
    STATE_STAPLES.setdefault(_n, _st)