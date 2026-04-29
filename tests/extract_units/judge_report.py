from typing import Any
from extract_units.models import TextUnitExtraction


def build_judge_report(
    judge_result: Any,
    automatic_extraction: TextUnitExtraction,
    manual_extraction: TextUnitExtraction,
) -> str:
    """Build the markdown report string for the LLM judge evaluation."""
    return f"""# LLM Judge Evaluation Report

**Score:** {judge_result.score}

## Comparison

{judge_result.comparison}

## Prompt Improvement Hints

{judge_result.prompt_improvement_hints}

---

### Automatic Extraction (raw)

```json
{automatic_extraction.model_dump_json(indent=2)}
```

### Manual Extraction (ground truth)

```json
{manual_extraction.model_dump_json(indent=2)}
```
"""
