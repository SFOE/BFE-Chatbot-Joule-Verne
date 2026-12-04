<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { backendHttp } from '@/services/http'
import UsageChartComponent from '@/components/UsageChartComponent.vue'
import {
  allWeekKeys,
  computeRange,
  weekKeyLabel,
  type ActivityRow,
  type WeekStat,
} from '@/services/usageActivity'

const { t } = useI18n()

const loading = ref(true)
const denied = ref(false)
const loadError = ref(false)
const rows = ref<ActivityRow[]>([])

// ---- Selectable time range (applies to every figure on the page) -------------
const PRESETS = ['12', '26', '52', 'all', 'custom'] as const
type Preset = (typeof PRESETS)[number]
const preset = ref<Preset>('52')
const customFrom = ref(0)
const customTo = ref(0)

const weekKeys = computed(() => allWeekKeys(rows.value))

const range = computed(() => {
  const keys = weekKeys.value
  if (!keys.length) return { from: 0, to: 0 }
  const last = keys[keys.length - 1]
  if (preset.value === 'custom') {
    const [lo, hi] = [customFrom.value, customTo.value].sort((x, y) => x - y)
    return { from: lo, to: hi }
  }
  if (preset.value === 'all') return { from: keys[0], to: last }
  return { from: keys[Math.max(0, keys.length - Number(preset.value))], to: last }
})

// Switching to "custom" starts from the range that was shown.
watch(preset, (now, before) => {
  if (now === 'custom' && before !== 'custom') {
    customFrom.value = range.value.from
    customTo.value = range.value.to
  }
})

const stats = computed(() => computeRange(rows.value, range.value.from, range.value.to))
const weeks = computed(() => stats.value.weeks)
const total = computed(() => stats.value.total)
const tableWeeks = computed(() => [...weeks.value].reverse())
const hasOrg = computed(() => stats.value.abteilungen.length > 0)

function weekLabel(w: WeekStat): string {
  return `${w.year}-W${String(w.week).padStart(2, '0')}`
}

function presetLabel(p: Preset): string {
  if (p === 'all') return t('stats_admin_range_all')
  if (p === 'custom') return t('stats_admin_range_custom')
  return t('stats_admin_range_weeks', { count: Number(p) })
}

// ---- People list upload ------------------------------------------------------
const uploading = ref(false)
const uploadMessage = ref('')
const uploadError = ref('')

const maxAbteilungEvents = computed(() =>
  Math.max(1, ...stats.value.abteilungen.map((a) => a.events)),
)

// The list is usually UTF-8; old Excel exports are Windows-1252.
async function readCsv(file: File): Promise<string> {
  const buffer = await file.arrayBuffer()
  try {
    return new TextDecoder('utf-8', { fatal: true }).decode(buffer)
  } catch {
    return new TextDecoder('windows-1252').decode(buffer)
  }
}

async function onPeopleSelected(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  uploading.value = true
  uploadMessage.value = ''
  uploadError.value = ''
  try {
    const csvText = await readCsv(file)
    const { data } = await backendHttp.put<{ people: number; recompute_started: boolean }>(
      'v1/admin/stats/people',
      { csv_text: csvText },
    )
    uploadMessage.value = t(
      data.recompute_started ? 'stats_admin_org_upload_ok_now' : 'stats_admin_org_upload_ok_weekly',
      { count: data.people },
    )
  } catch (e: unknown) {
    const detail = (e as { response?: { data?: { detail?: string } } }).response?.data?.detail ?? ''
    if (detail.startsWith('missing_columns')) uploadError.value = t('stats_admin_org_upload_columns')
    else if (detail === 'too_large') uploadError.value = t('stats_admin_org_upload_too_large')
    else if (detail === 'empty') uploadError.value = t('stats_admin_org_upload_empty')
    else uploadError.value = t('stats_admin_org_upload_error')
  } finally {
    uploading.value = false
  }
}

function barWidth(events: number): string {
  return `${Math.round((events / maxAbteilungEvents.value) * 100)}%`
}

async function load() {
  loading.value = true
  loadError.value = false
  try {
    const { data } = await backendHttp.get<{ rows: ActivityRow[] }>('v1/admin/stats/activity')
    rows.value = data.rows
  } catch (e: unknown) {
    const code = (e as { response?: { status?: number } }).response?.status
    if (code === 403) denied.value = true
    else loadError.value = true
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <div class="stats-admin">
    <h2>{{ t('stats_admin_title') }}</h2>

    <p v-if="loading" class="stats-hint">…</p>
    <p v-else-if="denied" class="doc-error" role="alert">{{ t('stats_admin_denied') }}</p>
    <p v-else-if="loadError" class="doc-error" role="alert">{{ t('stats_admin_load_error') }}</p>
    <p v-else-if="!rows.length" class="stats-hint">{{ t('stats_admin_empty') }}</p>

    <template v-else>
      <p class="stats-hint">{{ t('stats_admin_intro') }}</p>

      <div class="stats-range">
        <label for="stats-range-select">{{ t('stats_admin_range_label') }}</label>
        <select id="stats-range-select" v-model="preset">
          <option v-for="p in PRESETS" :key="p" :value="p">{{ presetLabel(p) }}</option>
        </select>
        <template v-if="preset === 'custom'">
          <label for="stats-range-from">{{ t('stats_admin_range_from') }}</label>
          <select id="stats-range-from" v-model.number="customFrom">
            <option v-for="k in weekKeys" :key="k" :value="k">{{ weekKeyLabel(k) }}</option>
          </select>
          <label for="stats-range-to">{{ t('stats_admin_range_to') }}</label>
          <select id="stats-range-to" v-model.number="customTo">
            <option v-for="k in weekKeys" :key="k" :value="k">{{ weekKeyLabel(k) }}</option>
          </select>
        </template>
        <span class="stats-hint">{{ t('stats_admin_chart_note', { count: weeks.length }) }}</span>
      </div>

      <div class="stats-cards">
        <div class="stats-card">
          <span class="stats-card-label">{{ t('stats_admin_total_events') }}</span>
          <span class="stats-card-value">{{ total.events }}</span>
        </div>
        <div class="stats-card">
          <span class="stats-card-label">{{ t('stats_admin_total_users') }}</span>
          <span class="stats-card-value">{{ total.unique_users }}</span>
        </div>
      </div>

      <UsageChartComponent :weeks="weeks" />

      <div class="stats-table-wrap">
        <table class="stats-table">
          <caption>
            {{
              t('stats_admin_table_caption')
            }}
          </caption>
          <thead>
            <tr>
              <th scope="col">{{ t('stats_admin_col_week') }}</th>
              <th scope="col" class="num">{{ t('stats_admin_col_events') }}</th>
              <th scope="col" class="num">{{ t('stats_admin_col_users') }}</th>
              <th scope="col" class="num">{{ t('stats_admin_col_new_users') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="w in tableWeeks" :key="weekLabel(w)">
              <th scope="row">{{ weekLabel(w) }}</th>
              <td class="num">{{ w.events }}</td>
              <td class="num">{{ w.unique_users }}</td>
              <td class="num">{{ w.new_users }}</td>
            </tr>
          </tbody>
          <tfoot>
            <tr>
              <th scope="row">{{ t('stats_admin_total_row') }}</th>
              <td class="num">{{ total.events }}</td>
              <td class="num">{{ total.unique_users }}</td>
              <td class="num">{{ total.new_users }}</td>
            </tr>
          </tfoot>
        </table>
      </div>
    </template>

    <section v-if="!denied" class="stats-org" aria-labelledby="stats-org-title">
      <h3 id="stats-org-title">{{ t('stats_admin_org_title') }}</h3>

      <p v-if="!hasOrg" class="stats-hint">{{ t('stats_admin_org_empty') }}</p>

      <template v-else>
        <ul class="org-bars" :aria-label="t('stats_admin_org_by_abteilung')">
          <li v-for="a in stats.abteilungen" :key="a.abteilung">
            <span class="org-bar-label">{{ a.abteilung }}</span>
            <span class="org-bar-track" aria-hidden="true">
              <span class="org-bar-fill" :style="{ width: barWidth(a.events) }"></span>
            </span>
            <span class="org-bar-value">{{ a.events }}</span>
          </li>
        </ul>

        <div class="stats-table-wrap">
          <table class="stats-table">
            <caption>
              {{
                t('stats_admin_org_table_caption')
              }}
            </caption>
            <thead>
              <tr>
                <th scope="col">{{ t('stats_admin_org_col_abteilung') }}</th>
                <th scope="col">{{ t('stats_admin_org_col_sektion') }}</th>
                <th scope="col" class="num">{{ t('stats_admin_col_events') }}</th>
                <th scope="col" class="num">{{ t('stats_admin_col_users') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="s in stats.sektionen" :key="`${s.abteilung}|${s.sektion}`">
                <th scope="row">{{ s.abteilung }}</th>
                <td>{{ s.sektion }}</td>
                <td class="num">{{ s.events }}</td>
                <td class="num">{{ s.users }}</td>
              </tr>
            </tbody>
            <tfoot v-if="stats.unmatched.users">
              <tr>
                <th scope="row" colspan="2">{{ t('stats_admin_org_unmatched') }}</th>
                <td class="num">{{ stats.unmatched.events }}</td>
                <td class="num">{{ stats.unmatched.users }}</td>
              </tr>
            </tfoot>
          </table>
        </div>
      </template>

      <p class="stats-hint">{{ t('stats_admin_org_intro') }}</p>

      <div class="stats-upload">
        <label class="stats-upload-btn" :class="{ disabled: uploading }">
          {{ t('stats_admin_org_upload') }}
          <input
            type="file"
            accept=".csv,text/csv"
            class="stats-upload-input"
            :disabled="uploading"
            @change="onPeopleSelected"
          />
        </label>
        <span class="stats-hint">{{ t('stats_admin_org_upload_hint') }}</span>
      </div>
      <p v-if="uploadMessage" class="stats-hint" role="status">{{ uploadMessage }}</p>
      <p v-if="uploadError" class="doc-error" role="alert">{{ uploadError }}</p>
    </section>
  </div>
</template>

<style scoped>
.stats-admin {
  max-width: 1100px;
  width: 100%;
  margin: 0 auto;
  padding: 1.5rem;
  overflow-y: auto;
  max-height: 100%;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

/* The page is a height-limited flex column that scrolls: children must keep their
   natural height instead of being squashed (the table wrapper collapsed to 0). */
.stats-admin > * {
  flex-shrink: 0;
}

.stats-hint {
  font-size: 0.85em;
  color: var(--color-muted);
  margin: 0;
}

.stats-cards {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.stats-card {
  flex: 1 1 200px;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  padding: 0.75rem 1rem;
  border: 1px solid var(--color-border);
  border-radius: var(--radius);
  background: var(--color-surface);
}

.stats-card-label {
  font-size: 0.8rem;
  color: var(--color-muted);
}

.stats-card-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--color-primary);
}

.stats-table-wrap {
  overflow-x: auto;
}

.stats-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}

.stats-table caption {
  text-align: left;
  font-weight: 600;
  padding: 0.5rem 0;
}

.stats-table th,
.stats-table td {
  padding: 0.4rem 0.6rem;
  border-bottom: 1px solid var(--color-border);
  text-align: left;
}

.stats-table th[scope='row'] {
  font-weight: 500;
}

.stats-table .num {
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.stats-org {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin-top: 1rem;
}

.stats-org > * {
  flex-shrink: 0;
}

.stats-range {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  flex-wrap: wrap;
  font-size: 0.9rem;
}

.stats-upload {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.stats-upload-btn {
  position: relative;
  display: inline-block;
  padding: 0.4rem 0.9rem;
  border: 1px solid var(--color-primary);
  border-radius: var(--radius);
  color: var(--color-primary);
  cursor: pointer;
}

.stats-upload-btn.disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* Visually hidden but still keyboard-focusable; the label shows the focus ring. */
.stats-upload-input {
  position: absolute;
  inset: 0;
  opacity: 0;
  cursor: pointer;
}

.stats-upload-btn:focus-within {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}

.org-bars {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}

.org-bars li {
  display: grid;
  grid-template-columns: 6rem 1fr 4rem;
  align-items: center;
  gap: 0.6rem;
}

.org-bar-track {
  height: 1rem;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius);
  overflow: hidden;
}

.org-bar-fill {
  display: block;
  height: 100%;
  background: var(--color-primary);
}

.org-bar-value {
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.stats-table tfoot th,
.stats-table tfoot td {
  font-weight: 700;
  border-top: 2px solid var(--color-border);
}
</style>
