import gradio as gr
import time

from agent247 import handle_message

custom_css = """
@import url('https://fonts.googleapis.com/css2?family=Oswald:wght@500;600;700&family=Poppins:wght@400;500;600;700&display=swap');

html, body {
    height: 100%;
    width: 100%;
    margin: 0;
    padding: 0;
    overflow: hidden;
}

body, .gradio-container {
    font-family: 'Poppins', sans-serif !important;
}

.gradio-container {
    width: 100% !important;
    max-width: 100% !important;
    height: 100vh !important;
    max-height: 100vh !important;
    margin: 0 !important;
    padding: 12px 20px !important;
    display: flex !important;
    flex-direction: column !important;
    box-sizing: border-box !important;
}

.gradio-container > .main,
.gradio-container .contain,
.gradio-container .wrap {
    width: 100% !important;
    max-width: 100% !important;
    box-sizing: border-box !important;
}

.gradio-container > .main,
.gradio-container .contain {
    display: flex !important;
    flex-direction: column !important;
    flex: 1 1 auto !important;
    min-height: 0 !important;
}

.app-header {
    text-align: center;
    padding: 4px 0 10px 0;
    flex-shrink: 0;
}

.app-header h1 {
    font-family: 'Oswald', sans-serif !important;
    font-size: 2.2rem;
    font-weight: 700;
    margin: 0;
    line-height: 1.1;
}

.app-header h1 span {
    color: #ff3b30;
}

.app-header p {
    margin: 4px 0 0 0;
    opacity: 0.75;
    font-size: 0.95rem;
}

#chat-box {
    width: 100% !important;
    flex: 1 1 auto !important;
    min-height: 0 !important;
    overflow-y: auto !important;
}

/* Keep "New chat" button on one line */
button {
    white-space: nowrap !important;
}

/* Fix scrollbar clipping inside the message input box */
textarea {
    overflow-x: hidden !important;
    overflow-y: auto !important;
    line-height: 1.5 !important;
    min-height: 44px !important;
    box-sizing: border-box !important;
}
"""

def respond(message, history):
    messages = []
    activity_indices = {}
    start_time = time.time()
    
    for event in handle_message(message):

        if event["type"] == "intent":
            messages.append(
                gr.ChatMessage(
                    role = "assistant",
                    content = f"Detected Intent: **{event['content']}**",
                    metadata = {
                        "title": "Classifying User Intent...",
                        "status": "done"
                    }
                )
            )

        elif event["type"] == "activity":
            stage = event["stage"]

            if event["status"] == "pending":
                messages.append(
                    gr.ChatMessage(
                        role = "assistant",
                        content = event.get("content", ""),
                        metadata = {
                            "title": event["title"],
                            "status": "pending"
                        }
                    )
                )

                activity_indices[stage] = len(messages) - 1

            elif event["status"] == "done":
                if stage in activity_indices:
                    index = activity_indices[stage]
                    messages[index].metadata["status"] = "done"

        elif event["type"] == "response":
            messages.append(
                gr.ChatMessage(
                    role = "assistant",
                    content = event["content"]
                )
            )

        # Update total execution time
        if messages and messages[0].metadata:
            total_time = round(time.time() - start_time, 2)
            messages[0].metadata["duration"] = total_time

        yield messages



custom_theme = gr.themes.Base(
    primary_hue=gr.themes.Color(
        c50="#fff0ef",
        c100="#ffe0de",
        c200="#ffc2bd",
        c300="#ff8f85",
        c400="#ff6256",
        c500="#ff3b30",
        c600="#e63228",
        c700="#c9251d",
        c800="#a51e18",
        c900="#821913",
        c950="#4d0c09"
    )
)

with gr.Blocks(theme=custom_theme, css=custom_css, fill_height=True) as demo:
    gr.HTML(
        """
        <div class="app-header">
            <h1>AGENT <span>247</span></h1>
            <p>Quick-Service Food, Simplified</p>
        </div>
        """
    )

    gr.ChatInterface(
        fn=respond,
        chatbot=gr.Chatbot(elem_id="chat-box", scale=1),
        fill_height=True,
        save_history=True
    )

demo.launch()