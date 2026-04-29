"""
LLM-as-a-judge evaluation test for extract_text_units.

Compares the automatic extraction output against manually curated expert
annotations and asks an LLM judge to produce:
  - A human-readable comparison
  - Improvement hints for the system / user prompts
  - A numeric score (0.0 – 1.0)

The judge result is persisted to `test_judge_result.md` for human review.
The test fails when the score drops below 0.9.
"""

import csv
import json
import os
from datetime import datetime
import pytest
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List

from extract_units.extract_units import extract_text_units
from extract_units.extract_units_system import EXTRACT_UNITS_SYSTEM_PROMPT
from extract_units.extract_units_user import EXTRACT_UNITS_USER_PROMPT
from extract_units.models import TextUnit, TextUnitExtraction
from shared.llm.deepseek_llm import invoke_llm

from tests.extract_units.judge_system_prompt import build_judge_system_prompt
from tests.extract_units.judge_user_prompt import build_judge_user_prompt
from tests.extract_units.judge_report import build_judge_report


# ---------------------------------------------------------------------------
# Judge response model
# ---------------------------------------------------------------------------


class JudgeResult(BaseModel):
    comparison: str = Field(
        description="Human-readable comparison between the manual and automatic text unit extractions"
    )
    prompt_improvement_hints: str = Field(
        description="Concrete suggestions for improving the system and user prompts"
    )
    score: float = Field(
        description="Overall quality score from 0.0 (worst) to 1.0 (best)"
    )


# ---------------------------------------------------------------------------
# Test fixtures
# ---------------------------------------------------------------------------

INPUT_TEXT = (
    (Path(__file__).parent / "../../transscripts/speech_1.txt")
    .read_text(encoding="utf-8")
    .strip()
)
MANUAL_CSV = Path(__file__).resolve().parent / "speech_1_units.csv"


def _load_manual_extraction(csv_path: Path) -> TextUnitExtraction:
    """Load expert-annotated text units from a CSV file."""
    units = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            units.append(
                TextUnit(
                    id=row["id"],
                    text=row["text"],
                    subject=row["subject"],
                    sentiment=row["sentiment"],
                )
            )
    return TextUnitExtraction(units=units)


MANUAL_EXTRACTION = _load_manual_extraction(MANUAL_CSV)


# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# Judge prompt
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Test
# ---------------------------------------------------------------------------

RESULT_DIR = Path(__file__).resolve().parent / "results"
SCORE_THRESHOLD = 0.9


def test_extract_text_units_with_llm_judge():
    """Run extract_text_units and have an LLM judge compare to expert annotations."""

    # 1. Run the extraction pipeline
    automatic_extraction = extract_text_units(INPUT_TEXT)

    # 2. Build judge prompts
    schema = JudgeResult.model_json_schema()
    judge_system = build_judge_system_prompt(schema=json.dumps(schema, indent=2))

    user_prompt_used = EXTRACT_UNITS_USER_PROMPT("Input text")
    judge_user = build_judge_user_prompt(
        input_text=INPUT_TEXT,
        manual=MANUAL_EXTRACTION,
        automatic=automatic_extraction,
        system_prompt=EXTRACT_UNITS_SYSTEM_PROMPT,
        user_prompt=user_prompt_used,
    )

    # 3. Invoke judge LLM
    raw_response = invoke_llm(judge_system, judge_user)
    judge_result = JudgeResult.model_validate_json(raw_response)

    # 4. Persist the result for human review (timestamped filename)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    result_file = RESULT_DIR / f"test_judge_result_{timestamp}.md"

    report = build_judge_report(
        judge_result=judge_result,
        automatic_extraction=automatic_extraction,
        manual_extraction=MANUAL_EXTRACTION,
    )
    result_file.write_text(report, encoding="utf-8")
    print(f"\n📄 Judge report written to {result_file}")

    # 5. Assert quality threshold
    assert judge_result.score >= SCORE_THRESHOLD, (
        f"LLM judge score {judge_result.score} is below the threshold of {SCORE_THRESHOLD}. "
        f"See {result_file} for details."
    )
