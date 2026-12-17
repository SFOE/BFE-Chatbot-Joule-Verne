import { useActiveChatStore } from '@/composables/useActiveChatStore'
import { backendHttp } from '@/services/http'
import type { TraceStep, Citation, ConfirmationRequest, FeedbackPayload, ModelInfo } from '@/types/chat'
import i18n from '@/i18n'

/**
 * Composable that handles sending a message and streaming the SSE response.
 */
export function useChat() {
  const store = useActiveChatStore()

  async function sendMessage(message: string) {
    if (!message.trim() || store.isStreaming) return

    // Add user message
    store.addMessage({ role: 'user', content: message })

    // Lock search mode after first message
    if (!store.searchModeLocked) {
      store.lockSearchMode()
    }

    // Prepare assistant placeholder
    store.addMessage({ role: 'assistant', content: '', traceSteps: [], citations: [] })
    store.isStreaming = true

    const traceSteps: TraceStep[] = []
    const citations: Citation[] = []
    const confirmations: ConfirmationRequest[] = []
    let fullText = ''

    // Build session attributes from uploaded docs. Set when there is anything
    // the agent needs to know about: inline text, Code Interpreter files, or
    // indexed ("teilweise") documents surfaced only via the summary.
    const hasInlineOrCi = store.textDocs.length > 0 || store.codeInterpreterDocs.length > 0
    const hasIndexed = store.indexedDocs.length > 0 || !!store.documentSummary

    let sessionAttributes: Record<string, string> | undefined
    if (hasInlineOrCi || hasIndexed) {
      sessionAttributes = {}
      if (hasInlineOrCi) {
        sessionAttributes.uploaded_document = store.textDocs.length > 0
          ? store.textDocs.map((d) => d.context).join('\n\n---\n\n')
          : '[Documents sent to Code Interpreter for analysis]'
        sessionAttributes.document_name = [
          ...store.textDocs.map((d) => d.name),
          ...store.codeInterpreterDocs.map((d) => d.name),
        ].join(', ')
        sessionAttributes.context_mode =
          store.codeInterpreterDocs.length > 0 && store.textDocs.length === 0
            ? 'code_interpreter'
            : store.textDocs.length > 1
              ? 'multi'
              : store.textDocs[0]?.context_mode ?? 'full'
      }
      // Agent-facing metadata for indexed documents whose text is not inlined.
      if (store.documentSummary) {
        sessionAttributes.document_summary = store.documentSummary
      }
    }

    // Build Code Interpreter payload. Prefer references (file_id) so the file
    // is loaded from S3 on demand instead of shipped every turn. Files without
    // a file_id (e.g. no persistence) fall back to sending base64 bytes.
    const ciDocs = store.codeInterpreterDocs
    const refDocs = ciDocs.filter((d) => d.file_id)
    const byteDocs = ciDocs.filter((d) => !d.file_id)

    const fileRefs = refDocs.length > 0
      ? refDocs.map((d) => ({
          file_id: d.file_id as string,
          name: d.name,
          media_type: d.media_type,
        }))
      : undefined

    const files = byteDocs.length > 0
      ? byteDocs.map((d) => ({
          name: d.name,
          media_type: d.media_type,
          data: d.data ?? '',
        }))
      : undefined

    try {
    // In "own choice" mode, send an explicit capabilities payload composed
    // from exactly the selected tools. The agent gets only these. Otherwise
    // fall back to the legacy fields (web_search / agent_type / specific_kb_id).
    const capabilities = store.customMode
      ? { static: Array.from(store.customTools), kb_ids: Array.from(store.customKbIds) }
      : undefined

      const response = await fetch('/v1/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message,
          session_id: store.sessionId,
          web_search: store.webSearchEnabled,
          agent_type: store.supersetMode
            ? 'superset'
            : store.specificKbId
              ? 'specific'
              : 'default',
          specific_kb_id: store.specificKbId || undefined,
          capabilities,
          locale: i18n.global.locale.value,
          session_attributes: sessionAttributes,
          files,
          file_refs: fileRefs,
        }),
      })

      if (!response.ok || !response.body) {
        store.updateLastAssistantMessage(i18n.global.t('error_server'))
        store.isStreaming = false
        return
      }

      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })

        // Parse SSE lines
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        let eventType = ''
        for (const line of lines) {
          if (line.startsWith('event: ')) {
            eventType = line.slice(7).trim()
          } else if (line.startsWith('data: ')) {
            const data = line.slice(6)
            handleEvent(eventType, data, traceSteps, citations, confirmations, (text) => {
              fullText += text
              store.updateLastAssistantMessage(fullText)
            }, (label) => {
              store.streamingStatus = label
            }, () => {
              store.setCitations([...citations])
            }, (model) => {
              store.setModel(model)
            })
          }
        }
      }

      store.setTraceSteps(traceSteps)
      store.setCitations(citations)
      if (confirmations.length) store.setConfirmations(confirmations)

      // Extract action groups/tools used from trace steps
      const toolsUsed: string[] = []
      const callingPrefixes = ['Aufruf: ', 'Appel : ', 'Chiamata: ', 'Calling: ']
      for (const step of traceSteps) {
        for (const prefix of callingPrefixes) {
          if (step.label.startsWith(prefix)) {
            toolsUsed.push(step.label.slice(prefix.length))
            break
          }
        }
      }

      // Auto-save interaction to S3 (with rating=null) so all interactions are
      // logged — unless the chat is marked "Sensible Dokumente", in which case
      // nothing is logged for this interaction.
      const msgIndex = store.messages.length - 1
      // Auto-save the interaction (rating=null) so all interactions are logged.
      // Skipped entirely when the chat is "Sensible Dokumente" — nothing is sent
      // or stored for this interaction.
      if (fullText && !store.sensitiveDocs) {
        try {
          const payload: FeedbackPayload = {
            session_id: store.sessionId,
            message_index: msgIndex,
            rating: null,
            user_query: message,
            agent_response: fullText,
            agent_variant: store.supersetMode
              ? 'superset'
              : store.customMode
              ? `custom:${[...Array.from(store.customTools), ...Array.from(store.customKbIds).map((k) => `kb:${k}`)].sort().join('+') || 'none'}`
              : store.specificKbId
                ? `specific:${store.specificKbId}`
                : store.webSearchEnabled
                  ? 'web_search'
                  : 'default',
            retrieved_chunks: citations.map((c) => ({ text: c.text, source: c.source })),
            tools_used: toolsUsed,
          }
          const res = await backendHttp.post<{ s3_key: string | null; timestamp: string | null }>(
            'v1/feedback',
            payload,
          )
          // Store S3 key and timestamp so subsequent ratings overwrite the same file
          const assistantMsg = store.messages[msgIndex]
          if (assistantMsg && assistantMsg.role === 'assistant') {
            assistantMsg.feedbackS3Key = res.data.s3_key
            assistantMsg.feedbackTimestamp = res.data.timestamp
          }
        } catch {
          // Silent fail — auto-save is best-effort
        }
      }

      // Persist the conversation for later continuation (opt-in, best-effort).
      // Independent of the feedback auto-save above.
      if (fullText) {
        await store.persistConversation()
      }
    } catch (error) {
      store.updateLastAssistantMessage(i18n.global.t('error_connection'))
    } finally {
      store.streamingStatus = ''
      store.isStreaming = false
    }
  }

  return { sendMessage }
}

function handleEvent(
  eventType: string,
  data: string,
  traceSteps: TraceStep[],
  citations: Citation[],
  confirmations: ConfirmationRequest[],
  onToken: (text: string) => void,
  onTrace: (label: string) => void,
  onCitation: () => void,
  onModel: (model: ModelInfo) => void,
) {
  try {
    const parsed = JSON.parse(data)

    switch (eventType) {
      case 'token':
        onToken(parsed.text)
        break
      case 'trace':
        traceSteps.push({ label: parsed.label, detail: parsed.detail })
        onTrace(parsed.label)
        break
      case 'model':
        onModel({ tier: parsed.tier, model_id: parsed.model_id })
        break
      case 'citation':
        citations.push({ source: parsed.source, text: parsed.text, source_type: parsed.source_type })
        onCitation()
        break
      case 'confirmation':
        confirmations.push({
          tool: parsed.tool ?? '',
          planned_action: parsed.planned_action,
          arguments: parsed.arguments ?? {},
          token: parsed.token,
        })
        break
      case 'error':
        onToken(`\n\n⚠️ ${parsed.detail || i18n.global.t('error_generic')}`)
        break
      case 'done':
        break
    }
  } catch {
    // Skip malformed events
  }
}
