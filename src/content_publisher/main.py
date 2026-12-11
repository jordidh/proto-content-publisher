#!/usr/bin/env python
import os
from datetime import date, datetime, time
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel

from crewai.flow import Flow, listen, router, start

from content_publisher.crews.content_crew.content_crew import ContentCrew
from content_publisher.tools.social_client import post_to_instagram, post_to_x
from content_publisher.tools.telegram_client import (
    send_long_text,
    send_message,
    wait_for_approval,
)
from content_publisher.tools.wordpress_client import create_post

load_dotenv()


class ContentState(BaseModel):
    # One bell tower from inputs/llista-esglesies-campanars.csv.
    index: int = 0
    municipality: str = "Adons"
    parish: str = "Sant Vicenç"
    # PDF page range with the tower's section in the book (mapping still open, see docs/decisions.md).
    pages: str = "11-11"
    final_post: str = ""
    wordpress_link: str = ""
    social_x: str = ""
    social_instagram: str = ""
    # Public image URL for Instagram. Nothing sets it yet: the images step is still to be built.
    instagram_image_url: str = ""
    # Shown to the supervisor with the post.
    fact_check_ok: bool = True
    fact_check_summary: str = ""
    enough_material: bool = True
    material_reason: str = ""


class ContentFlow(Flow[ContentState]):

    @start()
    def plan_content(self, crewai_trigger_payload: dict = None):
        print("Planning content")

        if crewai_trigger_payload:
            for field in ("index", "municipality", "parish", "pages"):
                if field in crewai_trigger_payload:
                    setattr(self.state, field, crewai_trigger_payload[field])
            print(f"Using trigger payload: {crewai_trigger_payload}")

        print(f"Tower: {self.state.municipality} ({self.state.parish}), pages {self.state.pages}")

    @listen(plan_content)
    def generate_content(self):
        print(f"Generating content for {self.state.municipality}")
        result = (
            ContentCrew()
            .crew()
            .kickoff(
                inputs={
                    "index": self.state.index,
                    "municipality": self.state.municipality,
                    "parish": self.state.parish,
                    "pages": self.state.pages,
                    "min_words": int(os.getenv("CONTENT_MIN_WORDS", "100")),
                }
            )
        )

        research = result.tasks_output[0].pydantic  # research_section
        draft = result.tasks_output[1].pydantic  # draft_post
        fact_check = result.tasks_output[2].pydantic  # fact_check
        social = result.tasks_output[3].pydantic  # write_social
        self.state.final_post = f"# {draft.title}\n\n{draft.body_markdown}\n"
        self.state.social_x = social.x_text
        self.state.social_instagram = social.instagram_caption
        self.state.fact_check_ok = fact_check.all_supported
        self.state.fact_check_summary = fact_check.summary
        self.state.enough_material = research.enough_material
        self.state.material_reason = research.reason

        print(f"Facts supported by the book: {fact_check.all_supported}")
        print(f"Fact check: {fact_check.summary}")
        print("Content generated")

    @listen(generate_content)
    def save_content(self):
        print("Saving content")
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        with open(output_dir / "post.md", "w") as f:
            f.write(self.state.final_post)
        print("Post saved to output/post.md")
        return self.state.final_post

    @router(save_content)
    def request_approval(self) -> Literal["approved", "rejected"]:
        """Send the post to the supervisor on Telegram and wait for yes or no.

        Nothing is published unless the answer is yes. No answer by APPROVAL_DEADLINE
        (default 21:00, today) counts as no.
        """
        deadline_time = time.fromisoformat(os.getenv("APPROVAL_DEADLINE", "21:00"))
        deadline = datetime.combine(date.today(), deadline_time)

        if self.state.fact_check_ok and self.state.enough_material:
            review = "Revisió: totes les afirmacions consten al llibre."
        else:
            problems = []
            if not self.state.enough_material:
                problems.append(f"el llibre té poc material: {self.state.material_reason}")
            if not self.state.fact_check_ok:
                problems.append(f"hi ha afirmacions que el llibre no confirma: {self.state.fact_check_summary}")
            review = "⚠️ Revisar abans de publicar: " + "; ".join(problems) + "."

        print(f"Sending the post to Telegram for approval (deadline {deadline:%H:%M})")
        send_message(f"Nou post per aprovar.\n\n{review}")
        send_long_text(self.state.final_post)
        send_message(
            "Missatges per a les xarxes (l'enllaç s'hi posa en publicar):\n\n"
            f"X:\n{self.state.social_x}\n\n"
            f"Instagram:\n{self.state.social_instagram}"
        )
        send_message(
            "Publico el post a WordPress i els missatges a X i Instagram?",
            buttons=[("✅ Sí, publica", "approve"), ("❌ No, cancel·la", "reject")],
        )

        answer = wait_for_approval(deadline)
        if answer == "approved":
            send_message("Aprovat. Publico el post.")
            print("Approved by the supervisor")
            return "approved"

        if answer == "rejected":
            send_message("Cancel·lat. No es publica res.")
            print("Rejected by the supervisor")
        else:
            send_message(f"No he rebut resposta abans de les {deadline:%H:%M}. No es publica res.")
            print("No answer before the deadline")
        return "rejected"

    @listen("rejected")
    def abort_publishing(self):
        print("Publishing aborted: the post was not approved. Nothing was published.")

    @listen("approved")
    def publish_to_wordpress(self):
        # WP_POST_STATUS=draft (default) saves the post in WordPress without making it public.
        status = os.getenv("WP_POST_STATUS", "draft")
        title, _, body = self.state.final_post.partition("\n\n")
        title = title.removeprefix("# ").strip()

        print(f"Creating WordPress post '{title}' with status '{status}'")
        post = create_post(title=title, body_markdown=body, status=status)
        self.state.wordpress_link = post["link"]
        print(f"WordPress post {post['id']} ({post['status']}): {post['link']}")

    @listen(publish_to_wordpress)
    def publish_social(self):
        # X and Instagram posts link to the web post, so they only go out once it is public.
        if os.getenv("WP_POST_STATUS", "draft") != "publish":
            print("Social posts skipped: the WordPress post is a draft, so it has no public link.")
            return

        x_text = self.state.social_x.replace("[POST_URL]", self.state.wordpress_link)
        caption = self.state.social_instagram.replace("[POST_URL]", self.state.wordpress_link)

        # SOCIAL_PUBLISH=true is the switch that lets the flow post to X and Instagram.
        if os.getenv("SOCIAL_PUBLISH", "false").lower() != "true":
            print("Social posts not sent: SOCIAL_PUBLISH is not 'true'.")
            print(f"X: {x_text}")
            print(f"Instagram: {caption}")
            return

        tweet_id = post_to_x(x_text)
        print(f"X post published: tweet {tweet_id}")

        if not self.state.instagram_image_url:
            print("Instagram post skipped: no image URL yet (the images step is not built).")
            return

        media_id = post_to_instagram(caption, self.state.instagram_image_url)
        print(f"Instagram post published: media {media_id}")


def kickoff():
    content_flow = ContentFlow()
    content_flow.kickoff()


def plot():
    content_flow = ContentFlow()
    content_flow.plot()


def run_with_trigger():
    """
    Run the flow with trigger payload.
    """
    import json
    import sys

    if len(sys.argv) < 2:
        raise Exception("No trigger payload provided. Please provide JSON payload as argument.")

    try:
        trigger_payload = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        raise Exception("Invalid JSON payload provided as argument")

    content_flow = ContentFlow()

    try:
        # Not returned: this is a console script, and a non-None return exits 1.
        content_flow.kickoff({"crewai_trigger_payload": trigger_payload})
    except Exception as e:
        raise Exception(f"An error occurred while running the flow with trigger: {e}")


if __name__ == "__main__":
    kickoff()
