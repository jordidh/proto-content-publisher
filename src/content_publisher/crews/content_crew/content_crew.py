import os

from crewai import Agent, Crew, Process, Task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.project import CrewBase, agent, crew, task

from content_publisher.crews.content_crew.models import (
    BookSection,
    FactCheckReport,
    SocialMessages,
    WebPost,
)
from content_publisher.tools.book_section_tool import BookSectionTool

DEFAULT_CONTENT_LLM = "anthropic/claude-sonnet-5-5"
POST_URL_TOKEN = "[POST_URL]"
X_LINK_LENGTH = 23  # X counts every link as 23 characters


def content_llm() -> str:
    """Model for the drafting agents, from CONTENT_LLM_MODEL in .env."""
    return os.getenv("CONTENT_LLM_MODEL") or DEFAULT_CONTENT_LLM


def min_words() -> int:
    return int(os.getenv("CONTENT_MIN_WORDS", "100"))


def min_words_guardrail(result):
    """Reject a draft shorter than CONTENT_MIN_WORDS; the agent retries with this message."""
    words = len(result.pydantic.body_markdown.split())
    if words < min_words():
        return (False, f"The post has {words} words. Write at least {min_words()} words.")
    return (True, result)


def x_length_guardrail(result):
    """Reject an X message over 280 characters, counting the link as 23."""
    text = result.pydantic.x_text.replace(POST_URL_TOKEN, "x" * X_LINK_LENGTH)
    if len(text) > 280:
        return (False, f"The X message has {len(text)} characters. Keep it to 280.")
    return (True, result)


@CrewBase
class ContentCrew:
    """Drafts one Catalan web post and its X and Instagram messages for one bell tower."""

    agents: list[BaseAgent]
    tasks: list[Task]

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    # Agents

    @agent
    def book_researcher(self) -> Agent:
        return Agent(
            config=self.agents_config["book_researcher"],  # type: ignore[index]
            tools=[BookSectionTool()],
            llm=content_llm(),
        )

    @agent
    def post_writer(self) -> Agent:
        return Agent(
            config=self.agents_config["post_writer"],  # type: ignore[index]
            llm=content_llm(),
        )

    @agent
    def fact_checker(self) -> Agent:
        return Agent(
            config=self.agents_config["fact_checker"],  # type: ignore[index]
            llm=content_llm(),
        )

    @agent
    def social_writer(self) -> Agent:
        return Agent(
            config=self.agents_config["social_writer"],  # type: ignore[index]
            llm=content_llm(),
        )

    # Tasks, in the order they run

    @task
    def research_section(self) -> Task:
        return Task(
            config=self.tasks_config["research_section"],  # type: ignore[index]
            output_pydantic=BookSection,
        )

    @task
    def draft_post(self) -> Task:
        return Task(
            config=self.tasks_config["draft_post"],  # type: ignore[index]
            output_pydantic=WebPost,
            context=[self.research_section()],
            guardrail=min_words_guardrail,
        )

    @task
    def fact_check(self) -> Task:
        return Task(
            config=self.tasks_config["fact_check"],  # type: ignore[index]
            output_pydantic=FactCheckReport,
            context=[self.research_section(), self.draft_post()],
        )

    @task
    def write_social(self) -> Task:
        return Task(
            config=self.tasks_config["write_social"],  # type: ignore[index]
            output_pydantic=SocialMessages,
            context=[self.draft_post()],
            guardrail=x_length_guardrail,
        )

    @crew
    def crew(self) -> Crew:
        """Creates the content crew: research, draft, fact check, social messages."""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
