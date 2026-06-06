from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uuid, random
from models import BloodRequest, DonorReply
from matcher import get_wave1, get_wave2
from state import create_request, get_request, update_donor_status, requests_store

app = FastAPI(title="Blood Donor Matching API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/request")
def create_blood_request(req: BloodRequest):
    request_id = str(uuid.uuid4())[:8].upper()
    wave1 = get_wave1(req.blood_group, req.neighborhood)
    if not wave1:
        return {"error": f"No eligible {req.blood_group} donors found near {req.neighborhood}"}
    request_data = create_request(request_id, req, wave1)
    return {
        "request_id": request_id,
        "message": f"Wave 1 started — {len(wave1)} donors contacted",
        "donors_contacted": len(wave1),
        "status": "active"
    }

@app.get("/status/{request_id}")
def get_status(request_id: str):
    req = get_request(request_id)
    if not req:
        return {"error": "Request not found"}
    return req

@app.post("/donor-reply")
def handle_donor_reply(reply: DonorReply):
    req = get_request(reply.request_id)
    if not req:
        return {"error": "Request not found"}
    status_map = {
        "confirm": "confirmed",
        "decline": "declined",
        "not_eligible": "not_eligible"
    }
    new_status = status_map.get(reply.reply, "declined")
    updated = update_donor_status(reply.request_id, reply.donor_id, new_status)
    contacted = updated["donors_contacted"]
    all_replied = all(d["status"] != "contacted" for d in contacted)
    if all_replied and updated["confirmed_count"] < updated["count_needed"]:
        already_ids = [d["donor_id"] for d in contacted]
        wave2 = get_wave2(
            updated["blood_group"],
            updated["neighborhood"],
            already_ids
        )
        for d in wave2:
            contacted.append({
                "donor_id": d["id"],
                "name": d["Name"],
                "blood_group": d["Blood Group"],
                "neighborhood": d["Neighbourhood"],
                "phone": d["phone"],
                "status": "contacted",
                "wave": 2
            })
        updated["wave"] = 2
    return updated

@app.post("/simulate-replies/{request_id}")
def simulate_donor_replies(request_id: str):
    req = get_request(request_id)
    if not req:
        return {"error": "Not found"}
    for donor in req["donors_contacted"]:
        if donor["status"] == "contacted":
            donor["status"] = random.choices(
                ["confirmed", "declined", "not_eligible"],
                weights=[0.5, 0.35, 0.15]
            )[0]
    req["confirmed_count"] = sum(
        1 for d in req["donors_contacted"] if d["status"] == "confirmed"
    )
    if req["confirmed_count"] >= req["count_needed"]:
        req["status"] = "fulfilled"
    return req

@app.get("/dashboard")
def get_dashboard():
    return {
        "total_requests": len(requests_store),
        "active": sum(1 for r in requests_store.values() if r["status"] == "active"),
        "fulfilled": sum(1 for r in requests_store.values() if r["status"] == "fulfilled"),
        "requests": list(requests_store.values())
    }

@app.get("/")
def health():
    return {"status": "ok", "message": "Blood Donor Matching API is running!"}