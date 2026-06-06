from pydantic import BaseModel
from typing import Optional

class BloodRequest(BaseModel):
    blood_group: str
    count: int
    neighborhood: str
    hospital: str
    urgency: str
    requester_name: Optional[str] = "Anonymous"

class DonorReply(BaseModel):
    request_id: str
    donor_id: int
    reply: str