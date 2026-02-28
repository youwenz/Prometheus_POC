import os

from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
from dotenv import load_dotenv

from jvm_qa_crew.settings import ACTIVE_CONFIG, CREW_CONFIG
# from jvm_qa_crew.tools.prometheus_tools import list_available_metrics, fetch_jvm_metrics

from jvm_qa_crew.tools.prometheus_tools import query_prometheus, get_metric_metadata, get_time_context, \
    search_metrics

# If you want to run a snippet of code before or after the crew starts,
# you can use the @before_kickoff and @after_kickoff decorators
# https://docs.crewai.com/concepts/crews#example-crew-class-with-decorators
load_dotenv()

@CrewBase
class JvmQaCrew():
    """JvmQaCrew crew"""

    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    def _create_llm(self):
        """Factory method to create LLM with dynamic config"""
        llm = LLM(
            model=ACTIVE_CONFIG["model"],
            base_url=ACTIVE_CONFIG.get("base_url"),
            api_key=ACTIVE_CONFIG.get("api_key"),
            temperature=ACTIVE_CONFIG.get("temperature", 0.1),
            timeout=ACTIVE_CONFIG.get("timeout", 120),
            # extra_headers={
            #     "Authorization": f"Bearer {ACTIVE_CONFIG.get('api_key')}"
            # }
        )
        cloud_llm = LLM(
            model="ollama/gpt-oss:120b-cloud",
            base_url="http://localhost:11434"
        )
        return cloud_llm


    @agent
    def scout(self) -> Agent:
        llm = self._create_llm()
        return Agent(
            config=self.agents_config['scout'],
            llm=llm,
            tools=[search_metrics, query_prometheus, get_metric_metadata, get_time_context],
            allow_delegation=False,
            verbose=CREW_CONFIG["verbose"],
            max_iter=CREW_CONFIG["max_iter"],
            max_rpm=CREW_CONFIG["max_rpm"],
        )

    @agent
    def analyst(self) -> Agent:
        llm = self._create_llm()
        return Agent(
            config=self.agents_config['analyst'],
            llm=llm,
            tools=[],  # Analyst reasons, doesn't query
            allow_delegation=True,
            verbose=CREW_CONFIG["verbose"],
        )

    @task
    def investigation_task(self) -> Task:
        return Task(config=self.tasks_config['investigation_task'])

    @task
    def validation_task(self) -> Task:
        return Task(config=self.tasks_config['validation_task'])

    @task
    def final_report_task(self) -> Task:
        return Task(config=self.tasks_config['final_report_task'])

    @crew
    def crew(self) -> Crew:
        """Returns configured Crew instance"""
        return Crew(
            agents=[self.scout(), self.analyst()],
            tasks=[
                self.investigation_task(),
                self.validation_task(),
                self.final_report_task()
            ],
            process=Process.hierarchical,
            manager_llm=self._create_llm(),
            verbose=CREW_CONFIG["verbose"],
            ssl_verify=False
        )