from datetime import datetime

requests_store = {}

def create_request(request_id, parsed_request, wave1_donors):
    requests_store[request_id] = {
        "id": request_id,
        "blood_group": parsed_request.blood_group,
        "count_needed": parsed_request.count,
        "hospital": parsed_request.hospital,
        "neighborhood": parsed_request.neighborhood,
        "urgency": parsed_request.urgency,
        "status": "active",
        "confirmed_count": 0,
        "created_at": datetime.now().isoformat(),
        "wave": 1,
        "donors_contacted": [
            {
                "donor_id": d["id"],
                "name": d["Name"],
                "blood_group": d["Blood Group"],
                "neighborhood": d["Neighbourhood"],
                "phone": d["phone"],
                "status": "contacted",
                "wave": 1
            }
            for d in wave1_donors
        ]
    }
    return requests_store[request_id]

def get_request(request_id):
    return requests_store.get(request_id)

def update_donor_status(request_id, donor_id, new_status):
    req = requests_store.get(request_id)
    if not req:
        return None
    for d in req["donors_contacted"]:
        if d["donor_id"] == donor_id:
            d["status"] = new_status
            break
    req["confirmed_count"] = sum(
        1 for d in req["donors_contacted"] if d["status"] == "confirmed"
    )
    if req["confirmed_count"] >= req["count_needed"]:
        req["status"] = "fulfilled"
    return req