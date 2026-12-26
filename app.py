import gradio as gr
from agent247 import handle_message

def respond(message, history):
    for event in handle_message(message):

        if event["type"] == "activity":
            yield gr.ChatMessage(
                content = event["title"],
                metadata = {
                    "title": "Classifying user intent.....",
                    "status": event["status"]
                },
            )

        elif event["type"] == "intent":
            yield gr.ChatMessage(
                role = "assistant",
                content = f"Detected Intent: {event['content']}"
            )

        elif event["type"] == "response":
            yield gr.ChatMessage(
                content = event["content"]
            )

demo = gr.ChatInterface(
    fn = respond,
    title = "AGENT 247",
    description = "Quick-Service Food, Simplified",
    save_history = True 
)

demo.launch()
