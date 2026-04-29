from .models import TextUnitExtraction

def EXTRACT_UNITS_USER_PROMPT(speech: str) -> str:
    schema = TextUnitExtraction.model_json_schema()
    return f"""
Analyze the following transcript enclosed in the <transcript> tags. 

First, internally process the text to break it down into meaningful, self-contained text units.
Second, for each unit, extract the verbatim text, identify its main subject, and determine its sentiment.
Third, format your final output strictly according to the provided JSON schema.

<transcript>
{speech}
</transcript>

You must return ONLY a single JSON object matching this exact schema:

{schema}
"""
