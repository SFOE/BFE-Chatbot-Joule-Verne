<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { backendHttp } from '@/services/http'
import UsageChartComponent, { type WeekStat } from '@/components/UsageChartComponent.vue'

interface Totals {
  events: number
  unique_users: number
  new_users: number
}

// The chart shows only the most recent year; the table lists every week.
const CHART_WEEKS = 52

const { t } = useI18n()

const loading = ref(true)
const denied = ref(false)
const loadError = ref(false)
const weeks = ref<WeekStat[]>([])
const total = ref<Totals | null>(null)

const chartWeeks = computed(() => weeks.value.slice(-CHART_WEEKS))
const latest = computed(() => (weeks.value.length ? weeks.value[weeks.value.length - 1] : null))
const tableWeeks = computed(() => [...weeks.value].reverse())

function weekLabel(w: WeekStat): string {
  return `${w.year}-W${String(w.week).padStart(2, '0')}`
}

async function load() {
  loading.value = true
  loadError.value = false
  try {
    const { data } = await backendHttp.get<{ weeks: WeekStat[]; total: Totals | null }>(
      'v1/admin/stats/usage',
    )
    weeks.value = data.weeks
    total.value = data.total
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
    <p v-else-if="!weeks.length" class="stats-hint">{{ t('stats_admin_empty') }}</p>

    <template v-else>
      <p class="stats-hint">{{ t('stats_admin_intro') }}</p>

      <div class="stats-cards">
        <div v-if="total" class="stats-card">
          <span class="stats-card-label">{{ t('stats_admin_total_events') }}</span>
          <span class="stats-card-value">{{ total.events }}</span>
        </div>
        <div v-if="total" class="stats-card">
          <span class="stats-card-label">{{ t('stats_admin_total_users') }}</span>
          <span class="stats-card-value">{{ total.unique_users }}</span>
        </div>
        <div v-if="latest" class="stats-card">
          <span class="stats-card-label">
            {{ t('stats_admin_latest_week', { week: weekLabel(latest) }) }}
          </span>
          <span class="stats-card-value">
            {{ latest.events }}
            <span class="stats-card-sub">
              / {{ latest.unique_users }} {{ t('stats_admin_col_users') }}
            </span>
          </span>
        </div>
      </div>

      <p class="stats-hint">{{ t('stats_admin_chart_note', { count: chartWeeks.length }) }}</p>
      <UsageChartComponent :weeks="chartWeeks" />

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
          <tfoot v-if="total">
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

.stats-card-sub {
  font-size: 0.8rem;
  font-weight: 400;
  color: var(--color-muted);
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

.stats-table tfoot th,
.stats-table tfoot td {
  font-weight: 700;
  border-top: 2px solid var(--color-border);
}
</style>
