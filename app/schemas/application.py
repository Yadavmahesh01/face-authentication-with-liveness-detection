from typing import Optional
from pydantic import BaseModel, Field
from pydantic import ConfigDict

class ApplicationCreate(BaseModel):
    employee_id: Optional[str] = Field(None, description="Optional unique employee identifier for the applicant")
    full_name: str = Field(..., description="Applicant's full name")
    email: str = Field(..., description="Applicant's email address")
    initial_deposit: int = Field(0, ge=0, description="Initial deposit amount in cents")
    password: str = Field(..., min_length=6, description="Applicant's password")
    
    # KYC Details
    date_of_birth: Optional[str] = Field(None, description="Date of birth in YYYY-MM-DD format")
    phone_number: Optional[str] = Field(None, description="Applicant's contact number")
    address: Optional[str] = Field(None, description="Applicant's residential address")
    government_id: Optional[str] = Field(None, description="Applicant's government ID number")

    model_config = ConfigDict(from_attributes=True)
