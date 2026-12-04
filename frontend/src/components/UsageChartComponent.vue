<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { downloadPng, downloadSvg } from '@/services/svgExport'

export interface WeekStat {
  year: number
  week: number
  events: number
  unique_users: number
  new_users: number
}

const props = defineProps<{ weeks: WeekStat[] }>()

const { t } = useI18n()

const svgEl = ref<SVGSVGElement | null>(null)

// ---- Download (SVG / PNG) --------------------------------------------------
function fileBase(): string {
  const first = labels.value[0]
  const last = labels.value[labels.value.length - 1]
  return first ? `usage-chart_${first}_${last}` : 'usage-chart'
}

// WIDTH/HEIGHT are declared below; reading them lazily keeps this order-independent.
const exportSize = () => ({ width: WIDTH, height: HEIGHT })
const onDownloadSvg = () => downloadSvg(svgEl.value!, exportSize(), fileBase())
const onDownloadPng = () => downloadPng(svgEl.value!, exportSize(), fileBase())

// Plain inline SVG (no chart library): two stacked line charts with a shared x-axis.
const WIDTH = 900
const LEFT = 60
const RIGHT = 20
const PANEL_HEIGHT = 280
const PANEL_GAP = 50
const TOP = 10
const TITLE_SPACE = 28
const BOTTOM_SPACE = 85 // room for the rotated week labels
const HEIGHT = TOP + PANEL_HEIGHT * 2 + PANEL_GAP + BOTTOM_SPACE
const MAX_X_LABELS = 12
const MAX_VALUE_LABELS = 20

function niceStep(maxValue: number, targetTicks = 4): number {
  const raw = Math.max(maxValue, 1) / targetTicks
  const exp = 10 ** Math.floor(Math.log10(raw))
  for (const m of [1, 2, 5, 10]) {
    if (raw <= m * exp) return m * exp
  }
  return 10 * exp
}

const labels = computed(() =>
  props.weeks.map((w) => `${w.year}-W${String(w.week).padStart(2, '0')}`),
)

interface PanelDef {
  id: string
  title: string
  color: string
  values: number[]
  showXLabels: boolean
}

const panels = computed(() => {
  const defs: PanelDef[] = [
    {
      id: 'events',
      title: t('stats_admin_events_per_week'),
      color: '#3b82f6',
      values: props.weeks.map((w) => w.events),
      showXLabels: false,
    },
    {
      id: 'users',
      title: t('stats_admin_users_per_week'),
      color: '#f97316',
      values: props.weeks.map((w) => w.unique_users),
      showXLabels: true,
    },
  ]

  const plotWidth = WIDTH - LEFT - RIGHT
  const every = Math.max(1, Math.ceil(labels.value.length / MAX_X_LABELS))

  return defs.map((def, index) => {
    const top = TOP + index * (PANEL_HEIGHT + PANEL_GAP)
    const plotTop = top + TITLE_SPACE
    const plotBottom = top + PANEL_HEIGHT
    const plotHeight = plotBottom - plotTop

    const step = niceStep(Math.max(0, ...def.values))
    const yMax = Math.ceil(Math.max(Math.max(0, ...def.values), 1) / step) * step

    const xAt = (i: number) =>
      def.values.length === 1
        ? LEFT + plotWidth / 2
        : LEFT + (plotWidth * i) / (def.values.length - 1)
    const yAt = (v: number) => plotBottom - (plotHeight * v) / yMax

    const ticks: { y: number; label: string }[] = []
    for (let v = 0; v <= yMax + 1e-9; v += step) ticks.push({ y: yAt(v), label: String(v) })

    return {
      ...def,
      top,
      plotTop,
      plotBottom,
      ticks,
      points: def.values.map((v, i) => `${xAt(i).toFixed(1)},${yAt(v).toFixed(1)}`).join(' '),
      dots: def.values.map((v, i) => ({
        x: xAt(i),
        y: yAt(v),
        value: v,
        label: labels.value[i],
      })),
      xTicks: labels.value.map((label, i) => ({
        x: xAt(i),
        label: def.showXLabels && i % every === 0 ? label : '',
      })),
      showValues: def.values.length <= MAX_VALUE_LABELS,
    }
  })
})
</script>

<template>
  <div class="usage-chart-wrap">
    <svg
      ref="svgEl"
      class="usage-chart"
      :viewBox="`0 0 ${WIDTH} ${HEIGHT}`"
      role="img"
      aria-labelledby="usage-chart-title usage-chart-desc"
      xmlns="http://www.w3.org/2000/svg"
    >
      <title id="usage-chart-title">{{ t('stats_admin_title') }}</title>
      <desc id="usage-chart-desc">{{ t('stats_admin_chart_desc') }}</desc>

      <g v-for="panel in panels" :key="panel.id">
        <text :x="LEFT" :y="panel.top + 16" class="chart-title">
          {{ panel.title }}
        </text>

        <g v-for="tick in panel.ticks" :key="tick.label">
          <line :x1="LEFT" :y1="tick.y" :x2="WIDTH - RIGHT" :y2="tick.y" class="chart-grid" />
          <text :x="LEFT - 8" :y="tick.y + 4" class="chart-axis-label" text-anchor="end">
            {{ tick.label }}
          </text>
        </g>

        <line :x1="LEFT" :y1="panel.plotTop" :x2="LEFT" :y2="panel.plotBottom" class="chart-axis" />
        <line
          :x1="LEFT"
          :y1="panel.plotBottom"
          :x2="WIDTH - RIGHT"
          :y2="panel.plotBottom"
          class="chart-axis"
        />

        <g v-for="(tick, i) in panel.xTicks" :key="i">
          <line
            :x1="tick.x"
            :y1="panel.plotBottom"
            :x2="tick.x"
            :y2="panel.plotBottom + 4"
            class="chart-axis"
          />
          <text
            v-if="tick.label"
            :x="tick.x"
            :y="panel.plotBottom + 16"
            class="chart-axis-label"
            text-anchor="end"
            :transform="`rotate(-45 ${tick.x} ${panel.plotBottom + 16})`"
          >
            {{ tick.label }}
          </text>
        </g>

        <polyline :points="panel.points" fill="none" :stroke="panel.color" stroke-width="2.5" />
        <g v-for="(dot, i) in panel.dots" :key="i">
          <circle :cx="dot.x" :cy="dot.y" r="3.5" :fill="panel.color">
            <title>{{ dot.label }}: {{ dot.value }}</title>
          </circle>
          <text
            v-if="panel.showValues"
            :x="dot.x"
            :y="dot.y - 8"
            class="chart-value"
            text-anchor="middle"
          >
            {{ dot.value }}
          </text>
        </g>
      </g>
    </svg>
    <div class="chart-actions">
      <button type="button" class="chart-action" @click="onDownloadPng">
        {{ t('stats_admin_download_png') }}
      </button>
      <button type="button" class="chart-action" @click="onDownloadSvg">
        {{ t('stats_admin_download_svg') }}
      </button>
    </div>
  </div>
</template>

<style scoped>
.usage-chart-wrap {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
  flex-shrink: 0;
}

.chart-actions {
  display: flex;
  gap: 0.5rem;
  justify-content: flex-end;
}

.chart-action {
  padding: 0.25rem 0.7rem;
  font: inherit;
  font-size: 0.85rem;
  color: var(--color-primary);
  background: transparent;
  border: 1px solid var(--color-primary);
  border-radius: var(--radius);
  cursor: pointer;
}

.chart-action:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}

.usage-chart {
  width: 100%;
  height: auto;
  flex-shrink: 0; /* the parent is a flex column; don't let it squash the chart */
  background: #fff;
  border: 1px solid var(--color-border);
  border-radius: var(--radius);
  font-family: inherit;
}

.chart-title {
  font-size: 17px;
  font-weight: 700;
  fill: var(--color-text);
}

.chart-grid {
  stroke: var(--color-border);
}

.chart-axis {
  stroke: var(--color-muted);
}

.chart-axis-label {
  font-size: 13px;
  fill: var(--color-muted);
}

.chart-value {
  font-size: 12px;
  fill: var(--color-text);
}
</style>
