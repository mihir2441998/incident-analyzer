from typing import Literal

from pydantic import BaseModel, Field
from agents import Runner
from code_analyzer.agents.log_analyzer import IncidentAnalysis
from code_analyzer.agents.system_prompts.sys_prompts import ROOT_CAUSE_ANALYZER
from code_analyzer.helper.agent_builder import build_agent


AGENT_NAME= "root_cause_analyzer"

class RootCauseAnalysis(BaseModel):
    incident_summary: str = Field(description="Concise summary of the incident.")
    identified_root_cause: str = Field(description="Most likely root cause supported by the findings.")
    supporting_evidence: list[str] = Field(description="Evidence supporting the identified root cause.")
    confidence_level: Literal["HIGH", "MEDIUM", "LOW"] = Field(
        description="Confidence in the root cause assessment."
    )


async def analyze_root_cause(incident_analysis: IncidentAnalysis) -> RootCauseAnalysis:
    agent = build_agent(system_prompt=ROOT_CAUSE_ANALYZER, tool=[], output_type=RootCauseAnalysis, name=AGENT_NAME)
    result = await Runner.run(agent, incident_analysis.model_dump_json())
    return result.final_output