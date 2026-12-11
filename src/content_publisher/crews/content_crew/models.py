from pydantic import BaseModel, Field


class BookSection(BaseModel):
    """What the book researcher found for one tower."""

    pages: str = Field(description="PDF page range read, e.g. '23-24'")
    text: str = Field(description="Section text, as printed in the book")
    enough_material: bool = Field(
        description="True if the section holds enough material for a web post"
    )
    reason: str = Field(description="One sentence explaining enough_material")


class WebPost(BaseModel):
    """The web post draft, in Catalan."""

    title: str = Field(description="Catalan title")
    body_markdown: str = Field(
        description="Catalan body in markdown, with [[IMAGE_1]] and [[IMAGE_2]] markers"
    )


class ClaimCheck(BaseModel):
    claim: str = Field(description="One factual claim from the draft")
    supported: bool = Field(description="True if the book section says it")
    evidence: str = Field(description="Exact quote from the book section; empty if not supported")


class FactCheckReport(BaseModel):
    """The fact checker's judgement of the draft."""

    claims: list[ClaimCheck]
    all_supported: bool = Field(description="True only if every claim is supported")
    summary: str = Field(description="One sentence summary")


class SocialMessages(BaseModel):
    """X and Instagram messages that link to the web post."""

    x_text: str = Field(description="Catalan, at most 280 characters, with [POST_URL] for the link")
    instagram_caption: str = Field(description="Catalan caption with [POST_URL] for the link")
