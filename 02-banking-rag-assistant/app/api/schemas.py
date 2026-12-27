
"""Request and response schemas for the Banking RAG API."""

from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


SearchMode = Literal["keyword", "vector", "hybrid"]

ResponseStatus = Literal[
    "answered",
    "abstained",
    "blocked",
    "clarification_required",
]


# --------------------------------------------------
# Request models
# --------------------------------------------------

class SearchRequest(BaseModel):
    """Validate banking policy search requests."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    query: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Banking policy search query.",
        examples=["High-risk customer KYC review frequency"],
    )

    mode: SearchMode = Field(
        default="hybrid",
        description="Search retrieval method.",
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Number of results to retrieve.",
    )

    filename: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="Optional document filename filter.",
    )


class AskRequest(BaseModel):
    """Validate banking policy question requests."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    question: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Question about banking policies.",
        examples=[
            "How often should high-risk customers "
            "undergo KYC review?"
        ],
    )

    mode: SearchMode = Field(
        default="hybrid",
        description="Search retrieval method.",
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Number of chunks to retrieve.",
    )

    filename: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="Optional document filename filter.",
    )


# --------------------------------------------------
# Response models
# --------------------------------------------------

class CitationResponse(BaseModel):
    """Represent a cited banking policy source."""

    source_id: str
    chunk_id: str
    filename: str
    document_title: str
    page_number: int
    section_title: str
    source_url: str


class SearchResultResponse(BaseModel):
    """Represent an individual search result."""

    chunk_id: str
    filename: str
    document_title: str
    source_url: str
    page_number: int
    section_title: str
    chunk_number: int
    content: str
    token_count: int
    score: float


class SearchResponse(BaseModel):
    """Represent a complete search response."""

    query: str
    mode: SearchMode
    result_count: int
    results: list[SearchResultResponse]
    latency_ms: float


class AskResponse(BaseModel):
    """Represent a complete grounded RAG response."""

    question: str
    answer: str
    status: ResponseStatus
    search_mode: SearchMode

    citations: list[CitationResponse] = Field(
        default_factory=list
    )

    retrieved_chunks: int = 0
    context_sources: int = 0
    context_tokens: int = 0

    model: str | None = None
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0

    retrieval_latency_ms: float = 0.0
    llm_latency_ms: float = 0.0
    total_latency_ms: float = 0.0

    validation_message: str = ""


class HealthResponse(BaseModel):
    """Represent application health."""

    status: str
    application: str
    version: str
    environment: str


class ReadinessResponse(BaseModel):
    """Represent application dependency readiness."""

    status: str
    dependencies: dict[str, str]


class IngestionResponse(BaseModel):
    """Represent document ingestion results."""

    status: str
    documents: int
    content_pages: int
    chunks: int
    total_tokens: int

    minimum_chunk_tokens: int
    maximum_chunk_tokens: int
    average_chunk_tokens: float

    embeddings: int
    embedding_dimensions: int
    indexed_documents: int
    elapsed_seconds: float


class ErrorResponse(BaseModel):
    """Represent a standardized API error."""

    error: str
    message: str
    request_id: str | None = None
