from pydantic import BaseModel, Field
from typing import List

class TextUnit(BaseModel):
    segment_id: str = Field(description="Assign a sequential ID, such as S001, S002, S003.")
    segment_text: str = Field(description="Provide the exact text of the Segment from the transcript.")
    subject_actor: str = Field(description="Identify the main actor, institution, group, person, collective identity, or abstract entity presented as acting, deciding, causing, experiencing, threatening, protecting, suffering, existing, or being evaluated. Do not include elements other than the word for the subject itself.")
    action_predicate: str = Field(description="Identify the main action, state, process, attribution, or relationship associated with the subject. This section could include verb+verb combinations, or verb+adjective. Do not interpret or make assumptions about the subject.")
    action_qualifier: str = Field(description="Identify words or phrases that describe how the action is performed or characterized, limited only to adverbs such as heavily, unfairly, repeatedly, secretly, violently, illegally, successfully, allegedly, strongly, finally, again, immediately, deliberately.")
    object_target: str = Field(description="Identify who or what receives the action, is affected by it, or is positioned as the target of the action.")
    temporal_reference: str = Field(description="Identify whether the Segment refers to the past, present, future, ongoing process, recurring pattern, historical period, immediate moment, or conditional future.")

class TextUnitExtraction(BaseModel):
    units: List[TextUnit] = Field(description="A list of extracted text units")
