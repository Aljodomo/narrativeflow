from .extract_units_system import EXTRACT_UNITS_SYSTEM_PROMPT
from .extract_units_user import EXTRACT_UNITS_USER_PROMPT
from .models import TextUnitExtraction
from shared.llm.deepseek_llm import invoke_llm

def extract_text_units(speech: str) -> TextUnitExtraction:
    print("Extracting text units from speech...")
    response = invoke_llm(EXTRACT_UNITS_SYSTEM_PROMPT, EXTRACT_UNITS_USER_PROMPT(speech))

    data = TextUnitExtraction.model_validate_json(response)
    print(f"[INFO] Successfully extracted units: {data}")
    return data