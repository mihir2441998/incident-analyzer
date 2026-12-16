from pydantic import BaseModel, Field
from agents import Runner
from code_analyzer.agents.solution_advisor import SolutionAnalysis
from code_analyzer.agents.system_prompts.sys_prompts import REPORT_GENERATOR
from code_analyzer.helper.agent_builder import build_agent

AGENT_NAME= "report-generator"

class Report(BaseModel):
    filename: str = Field(description="suggested file name for report")
    report: str = Field(description= "report markdown formatted text")

async def generate_report(solution_analysis: SolutionAnalysis) -> Report:
    agent = build_agent(system_prompt=REPORT_GENERATOR, tool=[], output_type=Report, name=AGENT_NAME)
    result = await Runner.run(agent, solution_analysis.model_dump_json())
    return result.final_output