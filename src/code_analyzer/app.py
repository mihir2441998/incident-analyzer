import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

import gradio as gr
from code_analyzer.handler import run_incident_analyzer

async def chat(message, history, files):
    chat_history = list(history or [])
    chat_history.append({"role": "user", "content": message})

    if not files:
        chat_history.append({
            "role": "assistant",
            "content": "⚠️ Please upload at least one log file for analysis.",
        })
        yield chat_history
        return

    yield chat_history

    try:
        async for update in run_incident_analyzer(description=message, file_paths=files):
            chat_history.append({"role": "assistant", "content": update})
            yield chat_history
    except Exception as error:
        chat_history.append({
            "role": "assistant",
            "content": f"❌ {type(error).__name__}: {str(error)[:1000]}",
        })
        yield chat_history
    

with gr.Blocks(title="Incident Investigator") as app:

    gr.Markdown("# AI Production Incident Investigator")
    gr.Markdown(
        "Describe your production incident and upload relevant application logs."
    )

    chatbot = gr.Chatbot(
        height=450,
        show_label=False,
    )

    message = gr.Textbox(
        label="Incident Description",
        placeholder="Describe the production issue...",
        lines=3
    )

    files = gr.File(
        label="Upload Application Logs",
        file_count="multiple",
        file_types=[".log", ".txt", ".json", ".zip"],
        type="filepath"
    )

    submit = gr.Button("Investigate Incident", variant="primary")

    submit.click(
        fn=chat,
        inputs=[message, chatbot, files],
        outputs=chatbot
    )

    message.submit(
        fn=chat,
        inputs=[message, chatbot, files],
        outputs=chatbot
    )


if __name__ == "__main__":
    app.launch()
