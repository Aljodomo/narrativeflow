from src.shared.llm.gemini_llm import gemini_chat
from src.shared.llm.LLMChat import LLMChat
import concurrent.futures
import os
import csv
import io
from dotenv import load_dotenv

load_dotenv()
from .extract_units_system import EXTRACT_UNITS_SYSTEM_PROMPT
from .extract_units_user import EXTRACT_UNITS_USER_PROMPT
from .models import TextUnitExtraction, TextUnit
from shared.llm.deepseek_llm import deepseek_llm
from langchain_experimental.text_splitter import SemanticChunker
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


def print_chunk_info(chunks: list[str]) -> None:
    print(f"[INFO] Split speech into {len(chunks)} chunks.")
    for i, chunk in enumerate(chunks, 1):
        print(f"  Chunk {i}: {len(chunk.split())} words ({len(chunk)} chars)")


def split_into_chunks_semantic(speech: str) -> list[str]:
    # Initialize embeddings and chunker
    print("Initializing SemanticChunker...")
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=os.getenv("GEMINI_API_KEY"),
        task_type="SEMANTIC_SIMILARITY",
    )
    text_splitter = SemanticChunker(embeddings, min_chunk_size=5000)

    speech = "\n".join([line for line in speech.splitlines() if line.strip()])

    # Split speech into chunks
    print("Splitting speech into semantic chunks...")
    chunks = text_splitter.split_text(speech)

    for i, chunk in enumerate(chunks):
        if len(chunk) > 10000:
            lChunks = text_splitter.split_text(chunk)
            chunks[i : i + 1] = lChunks

    return chunks


def split_into_chunks_recursive(speech: str) -> list[str]:
    print("Initializing RecursiveCharacterTextSplitter...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=100000, chunk_overlap=50)

    # Clean up speech text
    speech = "\n".join([line for line in speech.splitlines() if line.strip()])

    print("Splitting speech into recursive chunks...")
    chunks = text_splitter.split_text(speech)
    return chunks


def read_from_csv(csv_str: str) -> list[TextUnit]:
    units = []
    reader = csv.DictReader(io.StringIO(csv_str), delimiter="|")
    for row in reader:
        units.append(TextUnit(**row))
    return units


def process_chunk(id: str, chunk_text: str) -> list[TextUnit]:
    print(f"Chunk-{id}: processing with LLM...")

    total_prompt = (EXTRACT_UNITS_SYSTEM_PROMPT) + EXTRACT_UNITS_USER_PROMPT(chunk_text)

    total_prompt_size_words = len(total_prompt.split())
    print(
        f"Chunk-{id}: Size including prompts is {total_prompt_size_words} words ({len(total_prompt)} chars)"
    )

    llm = deepseek_llm(use_pro=True)

    chat = LLMChat(baseChatModel=llm, systemPrompt=EXTRACT_UNITS_SYSTEM_PROMPT)

    response = chat.run(user_prompt=EXTRACT_UNITS_USER_PROMPT(chunk_text))

    print(f"\nChunk-{id}: validating CSV data...")
    try:
        units = read_from_csv(response)
    except Exception as e:
        print(f"Chunk-{id}: Validation error: {e}")
        print(f"Chunk-{id}: Raw response:\n{response}")
        raise e
    print(f"Chunk-{id}: processed.")
    return units


def process_chunks_parallel(chunks: list[str]) -> list[TextUnit]:
    all_units = []
    with concurrent.futures.ThreadPoolExecutor() as executor:
        # Submit tasks and keep track of them to preserve order
        futures = [
            executor.submit(process_chunk, i, chunk)
            for i, chunk in enumerate(chunks, 1)
        ]
        for future in futures:
            units = future.result()  # Will raise exception if process_chunk failed
            all_units.extend(units)
    return all_units


def process_chunks_sequential(chunks: list[str]) -> list[TextUnit]:
    all_units = []
    for i, chunk in enumerate(chunks, 1):
        units = process_chunk(i, chunk)
        all_units.extend(units)
    return all_units


def extract_text_units(speech: str) -> TextUnitExtraction:
    print("Extracting text units from speech...")

    print(
        f"---TEST---: {LLMChat(deepseek_llm()).run('What is the capital of France?')}"
    )

    chunks = split_into_chunks_recursive(speech)

    print_chunk_info(chunks)

    confirm = input("\nProceed to send to LLM? (y/n): ").strip().lower()
    if confirm != "y":
        print("Aborted.")
        import sys

        sys.exit(0)

    # Process chunks in parallel
    all_units = process_chunks_parallel(chunks)

    # Re-assign sequential IDs
    print("Re-assigning sequential IDs...")
    for i, unit in enumerate(all_units, 1):
        unit.segment_id = f"S{i:04d}"

    print(f"[INFO] Successfully extracted a total of {len(all_units)} units.")
    return TextUnitExtraction(units=all_units)
