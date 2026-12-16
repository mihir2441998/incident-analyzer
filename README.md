# AI Production Incident Investigator

A Gradio chat app that analyzes an incident description and uploaded application logs. It uses OpenAI Agents SDK agents to produce structured log findings, a root-cause analysis, recommended actions, and a Markdown incident report exported as a PDF.

## Features

- Upload `.log`, `.txt`, `.json` files.
- Stream investigation stages into the Gradio chat.
- Analyze logs, infer a likely root cause, and recommend solutions.
- Generate a Markdown report and save it as a PDF in `reports/`.
- Group the agent calls under an OpenAI trace and show its link in the chat and application logs.

The current workflow analyzes descriptions and logs; it does not inspect source-code files.

## Requirements

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)
- An OpenAI API key with API billing enabled

OpenAI API billing is separate from a ChatGPT subscription.

## Setup

From the project root, install the dependencies:

```sh
uv sync
```

Create a `.env` file in the project root with your API key and optional model override:

```env
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-6-luna
```

`OPENAI_MODEL` defaults to `gpt-6-luna` if omitted. Keep `.env` private; it is excluded from Git.

## Run the app

From the project root:

```sh
uv run --env-file .env -- python -m code_analyzer.app
```

Open the local URL printed in the terminal, usually `http://127.0.0.1:7860`.

Enter an incident description, attach at least one log file, and select **Investigate Incident**. ZIP uploads are read in memory; supported files inside a ZIP are `.log`, `.txt`, and `.json`.

Example files are in [`sample-data/`](sample-data/):

- [`sample-user-prompt.txt`](sample-data/sample-user-prompt.txt)
- [`connection-pool-incident.log`](sample-data/connection-pool-incident.log)

## Investigation flow

The handler runs these agents in sequence:

1. Incident analyzer summarizes the description and identifies missing details.
2. Log analyzer extracts errors, exceptions, timestamps, and evidence from the uploaded logs.
3. Root-cause analyzer evaluates the log findings.
4. Solution advisor recommends corrective and preventive actions.
5. Report generator formats the findings as Markdown.

The report PDF is written to the project-root `reports/` directory, which is created automatically. The generated filename is based on the report agent's suggested filename.

## Screenshots

### Gradio incident investigation

![Gradio app showing an incident description, uploaded log file, progress messages, and generated report](docs/images/gradio-app.png)

### OpenAI Agents SDK trace

![OpenAI trace viewer showing the incident analyzer, log analyzer, root-cause analyzer, solution advisor, and report generator spans](docs/images/openai-trace.png)

## OpenAI traces

The handler groups the agent runs for each investigation under an **Incident investigation** trace. A trace link appears in the Gradio chat and in the terminal logs. Open it while signed in to the OpenAI Platform to inspect the model generations and agent spans.

Tracing requires a valid `OPENAI_API_KEY` and network access to OpenAI. Trace export is flushed when an investigation finishes.

Uploaded logs and incident descriptions are sent to the OpenAI API for analysis. Traces may include model inputs and outputs, so avoid uploading secrets or sensitive data unless your organization permits it.

## Troubleshooting

- **401 authentication error:** Check that `.env` contains a valid OpenAI API key under `OPENAI_API_KEY`, then restart the app.
- **429 rate limit or quota error:** Check your OpenAI API usage limits and billing balance; wait and retry if the limit is temporary.
- **No trace appears:** Confirm tracing is not disabled with `OPENAI_AGENTS_DISABLE_TRACING=1`, and check the terminal for trace-export errors.
- **PDF export error:** Run `uv sync` to install the declared dependencies, including `fpdf2` and `markdown`.
