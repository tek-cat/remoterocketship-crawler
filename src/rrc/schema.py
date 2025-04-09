from typing import List, Optional
from pydantic import BaseModel, HttpUrl
from datetime import datetime
import rrc.date

class Company(BaseModel):
    name: str
    website: HttpUrl
    linkedin: HttpUrl
    description: str
    employee_count: str
    industries: List[str]

class Job(BaseModel):
    title: str
    company: Company
    location: str
    salary: str
    posted: str
    posted_iso: str = ""
    employment_type: str
    experience_levels: List[str]
    role: str
    technologies: List[str]
    skills: List[str]
    tools: List[str]
    apply_url: HttpUrl
    description: str
    requirements: List[str]
    benefits: List[str]
    certifications: List[str]
    domain_knowledge: List[str]

    def __init__(self, now=datetime.now().isoformat(), **data):
        super().__init__(**data)
        self.posted_iso = date.parse(self.posted, now).isoformat()
