# ------ 1. Imports --------------------
import os
import json
import traceback

import torch
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)
from peft import PeftModel
# --------------------------------------

# ------ 2. Paths ----------------------
INTENT_BASE = "distilbert-base-uncased"
AGENT247_INTENT_ROUTER = "models/Agent_247_Intent_Router"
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

# ------- MAIN PIPELINE ----------------
def handle_message(message: str):
    """
    Main entry point for AGENT 247.
    """

    try:
        if not isinstance(message, str) or not message.strip():
            raise ValueError("Message cannot be empty.")

        yield {
            "type": "activity",
            "stage": "classifying",
            "status": "pending",
            "title": "Classifying user intent....."
        }

        classification = classify_intent(message)
        intent = classification["intent"]

        yield {
            "type": "activity",
            "stage": "classifying",
            "status": "done",
            "title": "Classifying user intent....."
        }

        # Send intent information to the UI
        yield {
            "type": "intent",
            "content": intent
        }

    except Exception:
        traceback.print_exc()
        yield {
            "type": "response",
            "content": "I couldn't process your request. Try again."
        }
