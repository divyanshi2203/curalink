from pydantic import BaseModel
from typing import Optional, List


class PublicationOut(BaseModel):
    title:      str
    abstract:   Optional[str]  = None
    authors:    List[str]      = []
    year:       Optional[int]  = None
    journal:    Optional[str]  = None
    platform:   str            = ""
    url:        Optional[str]  = None
    rank_score: Optional[float] = None


class TrialOut(BaseModel):
    title:        str
    summary:      Optional[str]  = None
    status:       Optional[str]  = None
    eligibility:  Optional[str]  = None
    interventions: List[str]     = []
    conditions:   List[str]      = []
    locations:    List[str]      = []
    contact:      Optional[str]  = None
    phase:        Optional[str]  = None
    platform:     str            = "ClinicalTrials.gov"
    url:          Optional[str]  = None
    rank_score:   Optional[float] = None


class SourceOut(BaseModel):
    title:    str
    authors:  List[str]     = []
    year:     Optional[int] = None
    platform: str           = ""
    url:      Optional[str] = None
    snippet:  Optional[str] = None


class StructuredResponse(BaseModel):
    condition_overview: Optional[str] = None
    research_insights:  Optional[str] = None
    key_takeaway:       Optional[str] = None


class SessionContext(BaseModel):
    disease:  str = ""
    location: str = ""


class ChatResponse(BaseModel):
    session_id:          str
    answer:              str
    structured_response: StructuredResponse
    publications:        List[PublicationOut] = []
    trials:              List[TrialOut]       = []
    sources:             List[SourceOut]      = []
    context:             SessionContext       = SessionContext()


class SessionResponse(BaseModel):
    session_id: str
    messages:   list     = []
    context:    dict     = {}
    created_at: Optional[str] = None
