from pydantic import BaseModel, Field
from agents import Runner
from code_analyzer.agents.inicident_analyzer import Incident
from code_analyzer.helper.agent_builder import build_agent
from code_analyzer.agents.system_prompts.sys_prompts import LOG_ANALYZER

AGENT_NAME="log-analyzer"

class IncidentAnalysis(BaseModel):
    incident_summary: str = Field(description="Concise summary of the incident.")
    errors_identified: list[str] = Field(description="Errors found in the logs.")
    exception_details: list[str] = Field(description="Exception types, messages, and stack trace details.")
    relevant_timestamps: list[str] = Field(description="Timestamps related to the incident.")
    supporting_log_evidence: list[str] = Field(description="Log lines that support the findings.")
    potential_causes: list[str] = Field(description="Possible causes suggested by the evidence.")
    missing_evidence: list[str] = Field(description="Information needed to confirm the analysis.")
    investigation_summary: str = Field(description="Concise summary of the investigation.")


async def analyze_logs(incident: Incident, log_text: str) -> IncidentAnalysis:
    agent = build_agent(system_prompt=LOG_ANALYZER, tool=[], output_type=IncidentAnalysis, name=AGENT_NAME)
    prompt = (
        f"Incident details:\n{incident.model_dump_json(indent=2)}\n\n"
        f"Log contents:\n{log_text}"
    )
    result = await Runner.run(agent, input=prompt)
    return result.final_output