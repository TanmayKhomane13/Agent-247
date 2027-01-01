# ------ 1. Imports --------------------
import os
import json
import traceback

import torch
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    AutoModelForCausalLM,
    pipeline
)
from peft import PeftModel

from tools import (
    search_food
)

from prompts import (
    TOOL_SELECTION_PROMPT_TEMPLATE,
    GENERAL_SYSTEM_PROMPT,
    OUT_OF_SCOPE_PROMPT
)
# --------------------------------------

# ------ 2. Paths ----------------------
INTENT_BASE = "distilbert-base-uncased"
AGENT247_INTENT_ROUTER = "models/Agent_247_Intent_Router"

GENLLM_BASE = "Qwen/Qwen2.5-3B-Instruct"
# --------------------------------------

# ------ 3. Device Configuration -------
device = torch.device(
    "mps" if torch.backends.mps.is_available()
    else "cuda" if torch.cuda.is_available()
    else "cpu"
)
# --------------------------------------

# ------ 4. Load Models ----------------
# 1. Agent 247 Intent Router
print("Loading Agent 247 Intent Router....")
intent_tokenizer = AutoTokenizer.from_pretrained(INTENT_BASE, local_files_only = True)
intent_base_model = AutoModelForSequenceClassification.from_pretrained(INTENT_BASE, num_labels = 3)
agent247_intent_router = PeftModel.from_pretrained(
    intent_base_model,
    AGENT247_INTENT_ROUTER
).to(device)
agent247_intent_router.eval()
ID2LABEL = {
    0: "FOOD_QUERY",
    1: "GENERAL",
    2: "OUT_OF_SCOPE"
}
print("AGENT 247 Intent Router loaded.....")
os.system('clear')

# 2. Agent 247 GenLLM
print("Loading Agent 247 GenLLM...")
genLLM_base = AutoModelForCausalLM.from_pretrained(
    GENLLM_BASE,
    dtype = torch.float16,
    local_files_only = True
).to(device)
genLLM_tokenizer = AutoTokenizer.from_pretrained(GENLLM_BASE)

generator = pipeline(
    'text-generation',
    model = genLLM_base,
    tokenizer = genLLM_tokenizer,
    max_new_tokens = 1024,
    return_full_text = False
)

os.system("clear")

def generate_response(prompt: str) -> str:
    """Generate a response using GenLLM."""
    response = generator(prompt)

    return response[0]["generated_text"].strip()
# --------------------------------------

# -------- Intent Classification --------
def classify_intent(message: str) -> dict:
    """
    Predict the intent of a user message.
    """
    inputs = intent_tokenizer(
        message,
        return_tensors = 'pt',
        truncation = True,
        padding = True
    ).to(device)

    with torch.no_grad():
        outputs = agent247_intent_router(**inputs)
        predicted_id = torch.argmax(outputs.logits, dim = 1).item()

    return {
        "intent": ID2LABEL[predicted_id]
    }
# --------------------------------------

# ------- Register Tools ---------------
tools = [search_food]
available_tools = {
    t.name: t for t in tools
}
tool_descriptions = [
    {
        "name": t.name,
        "description": t.description,
        "arguments": t.args
    }
    for t in tools
]
Tool_Selection_Prompt = TOOL_SELECTION_PROMPT_TEMPLATE.format(
    tool_descriptions = json.dumps(tool_descriptions, indent = 2)
)
# --------------------------------------

# ------- MAIN PIPELINE ----------------
def handle_message(message: str):
    """
    Main entry point for AGENT 247.
    """

    try:
        if not isinstance(message, str) or not message.strip():
            raise ValueError("Message cannot be empty.")

        classification = classify_intent(message)
        intent = classification["intent"]

        # Send intent information to the UI
        yield {
            "type": "intent",
            "content": intent
        }

        if intent == "GENERAL":
            messages = [
                {
                    "role": "system",
                    "content": GENERAL_SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": message
                }
            ]

            formatted_prompt = genLLM_tokenizer.apply_chat_template(
                messages,
                tokenize = False,
                add_generation_prompt = True
            )

            answer = generate_response(formatted_prompt)

            yield {
                "type": "response",
                "content": answer
            }

        elif intent == "OUT_OF_SCOPE":
            messages = [
                {
                    "role": "system",
                    "content": OUT_OF_SCOPE_PROMPT
                },
                {
                    "role": "user",
                    "content": message
                }
            ]

            formatted_prompt = genLLM_tokenizer.apply_chat_template(
                messages,
                tokenize = False,
                add_generation_prompt = True
            )

            answer = generate_response(formatted_prompt)

            yield {
                "type": "response",
                "content": answer
            }

    except Exception:
        traceback.print_exc()
        yield {
            "type": "response",
            "content": "I couldn't process your request. Try again."
        }
