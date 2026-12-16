from pydantic import BaseModel, Field
from agents import Runner
from code_analyzer.helper.agent_builder import build_agent
from code_analyzer.agents.system_prompts.sys_prompts import INCIDENT_ANALYZER

AGENT_NAME= "incident-analyzer"

class Incident(BaseModel):
    summary: str = Field(description = "Summary of incident in a very concise manner")
    env: str = Field(description = "Name of environment in which incident occured")
    error_details: str = Field(description= "Error details found from logs provided or from user's description")
    is_log_available:  bool = Field(description="Indicates if log files are uploaded by user")
    missing_info: str = Field(description="Information missing from user's description or log files to understand the incident")
    next_agent: str = Field(description="Name of next agent from list of (log-analyzer, code-analyzer, root-cause-analyzer, solution-analyzer)")

async def analyze_incident(description: str) -> Incident:
    agent = build_agent(system_prompt=INCIDENT_ANALYZER, tool=[], output_type=Incident, name=AGENT_NAME)
    result = await Runner.run(agent, description)
    return result.final_output