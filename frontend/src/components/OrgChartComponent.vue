<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { downloadPng, downloadSvg } from '@/services/svgExport'

export interface OrgBar {
  abteilung: string
  events: number
  users: number
}

const props = defineProps<{ items: OrgBar[]; fileLabel: string }>()

const { t } = useI18n()
const svgEl = ref<SVGSVGElement | null>(null)

// Plain inline SVG (no chart library): one horizontal bar per Abteilung.
const WIDTH = 900
const LEFT = 80
const RIGHT = 150 // room for "453 (77 %)"
const TOP = 44
const ROW = 36
const BAR = 22
const BOTTOM = 16
const COLOR = '#3b82f6'

const height = computed(() => TOP + props.items.length * ROW + BOTTOM)

const bars = computed(() => {
  const max = Math.max(1, ...props.items.map((i) => i.events))
  const total = props.items.reduce((sum, i) => sum + i.events, 0) || 1
  const plotWidth = WIDTH - LEFT - RIGHT
  return props.items.map((item, i) => {
    const y = TOP + i * ROW
    const width = Math.max(1, (plotWidth * item.events) / max)
    return {
      ...item,
      y,
      width,
      percent: Math.round((item.events / total) * 100),
    }
  })
})

const exportSize = () => ({ width: WIDTH, height: height.value })
const onDownloadSvg = () => downloadSvg(svgEl.value!, exportSize(), `usage-org_${props.fileLabel}`)
const onDownloadPng = () => downloadPng(svgEl.value!, exportSize(), `usage-org_${props.fileLabel}`)
</script>

<template>
  <div class="org-chart-wrap">
    <svg
      ref="svgEl"
      class="org-chart"
      :viewBox="`0 0 ${WIDTH} ${height}`"
      role="img"
      aria-labelledby="org-chart-title org-chart-desc"
      xmlns="http://www.w3.org/2000/svg"
    >
      <title id="org-chart-title">{{ t('stats_admin_org_by_abteilung') }}</title>
      <desc id="org-chart-desc">{{ t('stats_admin_org_chart_desc') }}</desc>

      <text :x="LEFT" y="22" class="chart-title">{{ t('stats_admin_org_by_abteilung') }}</text>
      <line :x1="LEFT" :y1="TOP - 6" :x2="LEFT" :y2="height - BOTTOM" class="chart-axis" />

      <g v-for="bar in bars" :key="bar.abteilung">
        <text :x="LEFT - 10" :y="bar.y + BAR / 2 + 5" class="chart-category" text-anchor="end">
          {{ bar.abteilung }}
        </text>
        <rect :x="LEFT" :y="bar.y" :width="bar.width" :height="BAR" :fill="COLOR">
          <title>{{ bar.abteilung }}: {{ bar.events }} / {{ bar.users }}</title>
        </rect>
        <text :x="LEFT + bar.width + 8" :y="bar.y + BAR / 2 + 4" class="chart-value">
          {{ bar.events }} ({{ bar.percent }}%)
        </text>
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
.org-chart-wrap {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
  flex-shrink: 0;
}

.org-chart {
  width: 100%;
  height: auto;
  flex-shrink: 0;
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

.chart-axis {
  stroke: var(--color-muted);
}

.chart-category {
  font-size: 14px;
  font-weight: 600;
  fill: var(--color-text);
}

.chart-value {
  font-size: 12px;
  fill: var(--color-text);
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
</style>
