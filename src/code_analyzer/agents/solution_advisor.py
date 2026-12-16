from pydantic import BaseModel, Field
from agents import Runner
from code_analyzer.agents.root_cause_analyzer import RootCauseAnalysis
from code_analyzer.helper.agent_builder import build_agent
from code_analyzer.agents.system_prompts.sys_prompts import SOLUTION_ADVISOR
from typing import Literal

AGENT_NAME= "solution-advisor"

class SolutionAnalysis(BaseModel):
    incident_summary: str = Field(description="Concise summary of the incident.")
    identified_root_cause: str = Field(description="Root cause identified from the investigation.")
    recommended_solutions: list[str] = Field(description="Recommended ways to resolve the root cause.")
    code_or_configuration_changes: list[str] = Field(description="Specific code or configuration changes to consider.")
    preventive_measures: list[str] = Field(description="Actions to help prevent the incident from recurring.")
    implementation_priority: Literal["HIGH", "MEDIUM", "LOW"] = Field(description="Priority for implementing the recommendations.")
    potential_risks: list[str] = Field(description="Potential risks or side effects of the recommendations.")
    additional_investigation_required: list[str] = Field(description="Further investigation needed before or after implementation.")

async def advise_solution(root_cause_analysis: RootCauseAnalysis) -> SolutionAnalysis:
    agent = build_agent(system_prompt=SOLUTION_ADVISOR, tool=[], output_type=SolutionAnalysis, name=AGENT_NAME)
    result = await Runner.run(agent, root_cause_analysis.model_dump_json())
    return result.final_output