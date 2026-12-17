/** Types matching the backend API models. */

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
  traceSteps?: TraceStep[]
  citations?: Citation[]
  feedbackS3Key?: string | null
  feedbackTimestamp?: string | null
  /** Model that answered (only sent by agents with a model router). */
  model?: ModelInfo
}
export interface ModelInfo {
  tier: string
  model_id: string
}

export interface TraceStep {
  label: string
  detail?: string
}

export interface Citation {
  source: string
  text: string
  source_type?: string
}

export interface TextDoc {
  name: string
  page_count: number
  context: string
  context_mode: string
  file_id?: string  // present when the original was stored server-side
}

export interface CodeInterpreterDoc {
  name: string
  media_type: string
  data?: string  // base64 bytes (legacy/inline); omitted when referenced by file_id
  file_id?: string
}

export interface IndexedDoc {
  name: string
  doc_id: string
  chunk_count: number
  file_id?: string
}

export interface DocumentUploadResponse {
  text_docs: TextDoc[]
  code_interpreter_docs: CodeInterpreterDoc[]
  indexed_docs: IndexedDoc[]
  errors: { name: string; error: string; sensitivity_blocked?: boolean }[]
  /** Agent-facing metadata for indexed docs (name/type/size/preview). Empty when none. */
  document_summary?: string
}

export interface FeedbackPayload {
  session_id: string
  message_index: number
  rating: 'positive' | 'negative' | null
  user_query: string
  agent_response: string
  agent_variant: string
  comment?: string
  retrieved_chunks?: { text: string; source: string }[]
  tools_used?: string[]
  s3_key_override?: string | null
  original_timestamp?: string | null
  sensitive?: boolean
}

export interface SourceMetadata {
  filename: string
  bucket: string
  type: 'website' | 'fedlex' | 'document'
  source_url?: string
  fedlex_url?: string
  title?: string
  abbreviation?: string
}
