from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # App
    ENVIRONMENT: str = "production"
    RATE_LIMIT: str = "100/minute"
    ALLOWED_ORIGINS: List[str] = ["http://localhost:5173"]

    # AWS
    AWS_REGION: str = "eu-central-1"

    # AgentCore Runtime
    AGENTCORE_RUNTIME_ARN: str
    AGENTCORE_ENDPOINT_ARN: str = ""

    # S3 buckets
    FEEDBACK_BUCKET: str
    PDF_BUCKET: str
    EXTRACTED_BUCKET: str
    WEBSITE_BUCKET: str
    FEDLEX_BUCKET: str

    # Auth — comma-separated Cognito group names
    ALLOWED_COGNITO_GROUPS: str = ""

    # Per-KB write (upload + delete) allowlist by e-mail.
    # Format: "kb_id:email1|email2, kb_id2:email3"
    # A KB not listed here has NO write restriction (open to any authenticated
    # user). A KB listed with an empty list blocks all writes. Matching is
    # case-insensitive on the e-mail. Empty setting = current behaviour (open).
    UPLOAD_ALLOWED_EMAILS_BY_KB: str = ""

    # E-mails allowed to open the prompt admin page and edit the agent's system
    # prompts (comma- or pipe-separated, case-insensitive). Empty = nobody.
    PROMPT_ADMIN_EMAILS: str = ""
    # E-mails allowed to use the Superset agent mode (agent_type "superset"; its
    # tools can modify Superset). Comma- or pipe-separated, case-insensitive.
    # Empty = nobody.
    SUPERSET_ALLOWED_EMAILS: str = ""

    # E-mails allowed to open the usage statistics admin page (comma- or
    # pipe-separated, case-insensitive). Empty = nobody.
    STATS_ADMIN_EMAILS: str = ""

    # Name of the usage-report Lambda. When set, uploading a new people list on the
    # stats page re-runs the report right away (async). Empty = the Abteilung/Sektion
    # statistics are only refreshed by the weekly run.
    USAGE_REPORT_LAMBDA: str = ""

    # Knowledge base display names — comma-separated pairs
    # Multi-language: "id:DE_Name|FR_Name|IT_Name|EN_Name"
    # Single name (all locales): "id:Name"
    KB_DISPLAY_NAMES: str = ""

    # Specific (personal/group) knowledge bases selectable as a chat mode.
    # Format: "id:prefix:DE_Name|FR_Name|IT_Name|EN_Name" or "id:prefix:Name"
    # The prefix is the S3 folder the KB ingests from (used for uploads).
    SPECIFIC_KB_DISPLAY_NAMES: str = ""

    # S3 bucket holding the original uploaded documents for specific
    # (personal/group) KBs. This is the immutable "inbox" and the source of
    # truth for downloads/citations.
    SPECIFIC_KBS_BUCKET: str = ""

    # S3 bucket holding the processed/extracted content the specific KBs sync
    # from (extracted .txt / _partN.txt, passthrough copies, crawled website
    # text). Citations reference objects here; the backend maps them back to the
    # original file in SPECIFIC_KBS_BUCKET via each object's ".metadata.json"
    # sidecar (original_key attribute).
    SPECIFIC_KBS_EXTRACTED_BUCKET: str = ""

    # Presigned upload URL expiration in seconds
    UPLOAD_URL_EXPIRATION: int = 900

    # ------------------------------------------------------------------
    # Conversation history (persistent per-user chats)
    # ------------------------------------------------------------------
    # DynamoDB table holding the conversation index (one item per chat:
    # person_id/session_id/title/updated_at/mode_config) and per-user
    # preferences (the save opt-in flag). Empty => persistence disabled, the
    # app behaves exactly as before (ephemeral chats only).
    CONVERSATIONS_TABLE: str = ""

    # S3 bucket + prefix holding the full chat transcript JSON per conversation.
    # Reuses the feedback bucket; the Strands agent transcript lives under the
    # same sessions/ prefix. Empty bucket => persistence disabled.
    CONVERSATIONS_BUCKET: str = ""
    CONVERSATIONS_PREFIX: str = "sessions/"

    # Prefix for opt-out (short-lived) agent transcripts. Must match the agent's
    # EPHEMERAL_PREFIX. A dedicated 1-day S3 lifecycle rule guarantees cleanup
    # even if the active delete never fires.
    EPHEMERAL_PREFIX: str = "ephemeral/"

    # ------------------------------------------------------------------
    # Uploaded-document RAG (lightweight per-session index)
    # ------------------------------------------------------------------
    # Embedding model for indexing/searching uploaded chat documents. Same model
    # the knowledge bases use (multilingual DE/FR/IT/EN), so vector semantics are
    # consistent and the Bedrock invoke permission already exists for its ARN.
    EMBEDDING_MODEL_ID: str = "amazon.titan-embed-text-v2:0"
    EMBEDDING_DIMENSIONS: int = 1024

    # Size-based chunking (approx. token counts; ~4 chars/token). Kept close to
    # the KBs' 512/60 so chunk granularity matches the rest of the system.
    DOC_CHUNK_TOKENS: int = 512
    DOC_CHUNK_OVERLAP_TOKENS: int = 60

    # Number of chunks returned per document search.
    DOC_SEARCH_TOP_N: int = 5


settings = Settings()
