import logging
from pathlib import Path
from zipfile import ZipFile

from agents import flush_traces, trace
from code_analyzer.agents.inicident_analyzer import Incident, analyze_incident
from code_analyzer.agents.log_analyzer import IncidentAnalysis, analyze_logs

from code_analyzer.agents.report_generator import generate_report
from code_analyzer.agents.root_cause_analyzer import analyze_root_cause
from code_analyzer.agents.solution_advisor import advise_solution
from code_analyzer.helper.pdf_exporter import markdown_to_pdf

logger = logging.getLogger(__name__)

async def analyze_logs_from_path(incident: Incident, file_paths: list[str] | None) -> IncidentAnalysis:
    contents = []

    for file_path in file_paths or []:
        path = Path(file_path)

        if path.suffix.lower() == ".zip":
            with ZipFile(path) as archive:
                for member in archive.infolist():
                    if not member.is_dir() and Path(member.filename).suffix.lower() in {
                        ".log", ".txt", ".json"
                    }:
                        text = archive.read(member).decode("utf-8", errors="replace")
                        contents.append(f"--- {member.filename} ---\n{text}")
        else:
            text = path.read_text(encoding="utf-8", errors="replace")
            contents.append(f"--- {path.name} ---\n{text}")

    return await analyze_logs(incident=incident, log_text="\n".join(contents))


async def run_incident_analyzer(description: str, file_paths: list[str] | None):
    trace_url = None
    try:
        with trace("Incident investigation") as workflow_trace:
            trace_url = (
                "https://platform.openai.com/traces/trace"
                f"?trace_id={workflow_trace.trace_id}"
            )
            logger.info("OpenAI trace: %s", trace_url)
            yield f"Started investigation. [OpenAI trace]({trace_url})"

            yield "Analyzing incident..."
            incident = await analyze_incident(description=description)

            yield "Analyzing logs..."
            log_analysis = await analyze_logs_from_path(
                incident=incident,
                file_paths=file_paths,
            )

            yield "Analyzing root cause..."
            root_cause_analysis = await analyze_root_cause(
                incident_analysis=log_analysis,
            )

            yield "Advising solution..."
            solution_advice = await advise_solution(
                root_cause_analysis=root_cause_analysis,
            )

            yield "Generating report..."
            report = await generate_report(solution_analysis=solution_advice)

            yield f"Exporting report with filename {report.filename}..."
            pdf_path = markdown_to_pdf(report.report, report.filename)
            report_message = f"Report saved to `{pdf_path}`.\n\n{report.report}"
    finally:
        # Export the completed spans before reporting completion.
        flush_traces()
        if trace_url:
            logger.info("OpenAI trace: %s", trace_url)

    yield f"{report_message}\n\n[OpenAI trace]({trace_url})"



    


