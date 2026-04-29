from extract_units.models import TextUnitExtraction

def build_judge_user_prompt(
    input_text: str,
    manual: TextUnitExtraction,
    automatic: TextUnitExtraction,
    system_prompt: str,
    user_prompt: str,
) -> str:
    return f"""\
<input_text>
{input_text}
</input_text>

<manual_extraction>
{manual.model_dump_json(indent=2)}
</manual_extraction>

<automatic_extraction>
{automatic.model_dump_json(indent=2)}
</automatic_extraction>

<pipeline_system_prompt>
{system_prompt}
</pipeline_system_prompt>

<pipeline_user_prompt>
{user_prompt}
</pipeline_user_prompt>

Now compare the automatic extraction against the manual ground truth and
return your evaluation as a single JSON object.
"""
