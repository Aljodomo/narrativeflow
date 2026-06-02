"""
LangGraph workflow reimplementation of extract_text_units.

Uses map-reduce (Send API) for parallel chunk processing, SQLite checkpointer
for fault tolerance, and interrupt-based human-in-the-loop confirmation.
"""

import operator
import os
from pathlib import Path
from typing import Annotated, TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.constants import END, START
from langgraph.graph import StateGraph
from langgraph.types import Command, Send, interrupt

from .extract_units import (
    print_chunk_info,
    process_chunk,
    split_into_chunks_recursive,
)
from .models import TextUnit, TextUnitExtraction


# ---------------------------------------------------------------------------
# State definitions
# ---------------------------------------------------------------------------


class ExtractUnitsState(TypedDict):
    """Top-level graph state that flows through all nodes."""

    speech: str
    chunks: list[str]
    chunk_info: str
    aborted: bool
    units: Annotated[list[TextUnit], operator.add]
    result: TextUnitExtraction


class ChunkWorkerState(TypedDict):
    """Per-chunk state sent to each map worker via Send."""

    chunk_id: int
    chunk_text: str


# ---------------------------------------------------------------------------
# Graph nodes
# ---------------------------------------------------------------------------


def chunk_speech(state: ExtractUnitsState):
    """Split the input speech into chunks and prepare human-readable info."""
    print("Extracting text units from speech...")
    speech = state["speech"]
    chunks = split_into_chunks_recursive(speech)
    print_chunk_info(chunks)

    lines = [f"Split speech into {len(chunks)} chunks:"]
    for i, chunk in enumerate(chunks, 1):
        lines.append(f"  Chunk {i}: {len(chunk.split())} words ({len(chunk)} chars)")
    chunk_info = "\n".join(lines)

    return {"chunks": chunks, "chunk_info": chunk_info}


def confirm_proceed(state: ExtractUnitsState):
    """Pause for human confirmation before sending chunks to the LLM."""
    chunk_info = state["chunk_info"]
    answer = interrupt(f"{chunk_info}\n\nProceed to send to LLM? (y/n)")
    if str(answer).strip().lower() != "y":
        print("Aborted by user.")
        return {"aborted": True}
    print("User confirmed — proceeding with LLM processing.")
    return {"aborted": False}


def fan_out_chunks(state: ExtractUnitsState) -> list[Send] | str:
    """Conditional edge: fan out to process_chunk_node per chunk, or END on abort."""
    if state.get("aborted"):
        return END
    return [
        Send("process_chunk_node", {"chunk_id": i, "chunk_text": chunk})
        for i, chunk in enumerate(state["chunks"], 1)
    ]


def process_chunk_node(state: ChunkWorkerState):
    """Map worker: process a single chunk via the existing process_chunk function."""
    chunk_id = state["chunk_id"]
    chunk_text = state["chunk_text"]
    units = process_chunk(chunk_id, chunk_text)
    return {"units": units}


def reduce_results(state: ExtractUnitsState):
    """Collect all units, re-assign sequential IDs, and build the final result."""
    all_units = state.get("units", [])

    print("Re-assigning sequential IDs...")
    for i, unit in enumerate(all_units, 1):
        unit.segment_id = f"S{i:04d}"

    print(f"[INFO] Successfully extracted a total of {len(all_units)} units.")
    result = TextUnitExtraction(units=all_units)
    return {"result": result}


# ---------------------------------------------------------------------------
# Build the graph (module-level, compiled at runtime with checkpointer)
# ---------------------------------------------------------------------------

builder = StateGraph(ExtractUnitsState)

builder.add_node("chunk_speech", chunk_speech)
builder.add_node("confirm_proceed", confirm_proceed)
builder.add_node("process_chunk_node", process_chunk_node)
builder.add_node("reduce_results", reduce_results)

builder.add_edge(START, "chunk_speech")
builder.add_edge("chunk_speech", "confirm_proceed")
builder.add_conditional_edges(
    "confirm_proceed",
    fan_out_chunks,
    ["process_chunk_node", END],
)
builder.add_edge("process_chunk_node", "reduce_results")
builder.add_edge("reduce_results", END)


# ---------------------------------------------------------------------------
# SQLite checkpoint path
# ---------------------------------------------------------------------------

_CHECKPOINT_DIR = Path(__file__).resolve().parent.parent.parent / "checkpointer"
CHECKPOINT_DB_PATH = str(_CHECKPOINT_DIR / "checkpoints.sqlite")

THREAD_ID = "extract-text-units-run"


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------


def extract_text_units_langgraph(speech: str) -> TextUnitExtraction:
    """Run the extract-text-units workflow with map-reduce, checkpointing, and human-in-the-loop."""
    os.makedirs(_CHECKPOINT_DIR, exist_ok=True)

    with SqliteSaver.from_conn_string(CHECKPOINT_DB_PATH) as checkpointer:
        workflow = builder.compile(checkpointer=checkpointer)
        config = {"configurable": {"thread_id": THREAD_ID}}

        result = workflow.invoke({"speech": speech}, config=config)

        state = workflow.get_state(config)
        while state.next:
            if state.tasks and state.tasks[0].interrupts:
                interrupt_value = state.tasks[0].interrupts[0].value
                user_input = input(f"\n{interrupt_value}: ").strip().lower()
            else:
                user_input = "y"

            result = workflow.invoke(Command(resume=user_input), config=config)
            state = workflow.get_state(config)

        checkpointer.delete_thread(THREAD_ID)
        print(f"✓ Cleaned up checkpoints for thread '{THREAD_ID}'")

        if "result" not in result or result["result"] is None:
            print("Workflow aborted by user.")
            raise SystemExit(0)

        return result["result"]
