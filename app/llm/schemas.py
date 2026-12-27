from pydantic import BaseModel


class BusinessConcept(BaseModel):
    term: str
    definition: str
    example: str
