from .models import TextUnit


def EXTRACT_UNITS_USER_PROMPT(speech: str) -> str:
    columns = "|".join(TextUnit.model_fields.keys())
    return f"""
<task_execution>
Analyze the following transcript enclosed in the <transcript> tags according to the system instructions.

<transcript>
{speech}
</transcript>

<output_requirements>
1. You must return ONLY a single valid CSV format with the following columns:
{columns}
2. Do not include markdown formatting or any other text.
3. Use a pipe (|) character to separate columns instead of a comma.
4. Enclose all fields in double quotes if they contain pipes or newlines.
5. Always include all columns of the schema in all the rows of the output.
6. Always include the header row.
</output_requirements>
</task_execution>
"""
