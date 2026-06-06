import pandas as pd
from datetime import datetime

df = pd.read_csv("donors.csv")

NEIGHBOR_MAP = {
    ("Gulshan", "PECHS"): 0.7,
    ("Gulshan", "DHA"): 0.6,
    ("DHA", "Clifton"): 0.8,
    ("Clifton", "PECHS"): 0.7,
    ("Nazimabad", "Liaquatabad"): 0.8,
    ("Nazimabad", "North Karachi"): 0.6,
    ("Korangi", "Landhi"): 0.8,
    ("Korangi", "Malir"): 0.7,
    ("Saddar", "PECHS"): 0.7,
    ("Saddar", "Clifton"): 0.6,
    ("Orangi Town", "Baldia"): 0.8,
    ("Orangi Town", "Surjani"): 0.7,
    ("Lyari", "Saddar"): 0.7,
    ("Lyari", "Baldia"): 0.6,
    ("North Karachi", "Surjani"): 0.8,
}

def get_proximity(n1, n2):
    if n1 == n2:
        return 1.0
    key = (min(n1, n2), max(n1, n2))
    return NEIGHBOR_MAP.get(key, 0.2)

def is_eligible(last_donation_date_str):
    try:
        last = datetime.strptime(str(last_donation_date_str), "%Y-%m-%d")
        return (datetime.now() - last).days >= 90
    except:
        return False

def score_donor(donor_row, hospital_neighborhood):
    score = 0.0
    proximity = get_proximity(str(donor_row["Neighbourhood"]), hospital_neighborhood)
    score += proximity * 0.40
    score += float(donor_row["response_rate"]) * 0.30
    try:
        last = datetime.strptime(str(donor_row["Last donation date"]), "%Y-%m-%d")
        days_ago = (datetime.now() - last).days
        donation_score = min(days_ago / 365, 1.0)
    except:
        donation_score = 0.5
    score += donation_score * 0.20
    fatigue_penalty = min(int(donor_row["recent_requests_received"]) / 5, 1.0)
    score += (1 - fatigue_penalty) * 0.10
    return round(score, 3)

def get_ranked_donors(blood_group, neighborhood, exclude_ids=None):
    if exclude_ids is None:
        exclude_ids = []
    filtered = df[
        (df["Blood Group"] == blood_group) &
        (df["is_active"] == True) &
        (~df["id"].isin(exclude_ids))
    ].copy()
    filtered = filtered[
        filtered["Last donation date"].apply(is_eligible)
    ]
    filtered["score"] = filtered.apply(
        lambda row: score_donor(row, neighborhood), axis=1
    )
    ranked = filtered.sort_values("score", ascending=False)
    return ranked.to_dict("records")

def get_wave1(blood_group, neighborhood, wave_size=10):
    ranked = get_ranked_donors(blood_group, neighborhood)
    return ranked[:wave_size]

def get_wave2(blood_group, neighborhood, already_contacted_ids, wave_size=10):
    ranked = get_ranked_donors(blood_group, neighborhood,
                                exclude_ids=already_contacted_ids)
    return ranked[:wave_size]