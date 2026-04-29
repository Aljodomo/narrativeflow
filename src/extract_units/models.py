from pydantic import BaseModel, Field
from typing import List

class TextUnit(BaseModel):
    id: str = Field(description="Unique identifier for the text unit")
    text: str = Field(description="The verbatim text of the unit")
    subject: str = Field(description="The main subject or topic of this text unit")
    sentiment: str = Field(description="The sentiment expressed in the text unit (e.g., positive, negative, neutral)")

class TextUnitExtraction(BaseModel):
    units: List[TextUnit] = Field(description="A list of extracted text units")
