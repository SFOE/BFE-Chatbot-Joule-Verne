// Download an inline chart SVG as a standalone SVG or PNG file.
//
// The on-screen styling comes from scoped CSS, which a standalone file does not
// have. The export therefore embeds the same rules with the resolved theme colours
// and adds a white background.

const NS = 'http://www.w3.org/2000/svg'
const PNG_SCALE = 2 // sharper in documents and slides

export interface ExportSize {
  width: number
  height: number
}

function standaloneMarkup(svg: SVGSVGElement, { width, height }: ExportSize): string {
  const css = getComputedStyle(svg)
  const color = (name: string, fallback: string) => css.getPropertyValue(name).trim() || fallback
  const text = color('--color-text', '#111')
  const border = color('--color-border', '#e5e7eb')
  const muted = color('--color-muted', '#666')

  const clone = svg.cloneNode(true) as SVGSVGElement
  clone.setAttribute('xmlns', NS)
  clone.setAttribute('width', String(width))
  clone.setAttribute('height', String(height))
  clone.setAttribute('font-family', 'Arial, Helvetica, sans-serif')

  const style = document.createElementNS(NS, 'style')
  style.textContent =
    `.chart-title{font-size:17px;font-weight:700;fill:${text}}` +
    `.chart-grid{stroke:${border}}.chart-axis{stroke:${muted}}` +
    `.chart-axis-label{font-size:13px;fill:${muted}}` +
    `.chart-category{font-size:14px;font-weight:600;fill:${text}}` +
    `.chart-value{font-size:12px;fill:${text}}`
  const background = document.createElementNS(NS, 'rect')
  background.setAttribute('width', '100%')
  background.setAttribute('height', '100%')
  background.setAttribute('fill', '#fff')
  clone.prepend(background)
  clone.prepend(style)
  return new XMLSerializer().serializeToString(clone)
}

function save(href: string, filename: string) {
  const a = document.createElement('a')
  a.href = href
  a.download = filename
  document.body.appendChild(a)
  a.click()
  a.remove()
}

export function downloadSvg(svg: SVGSVGElement, size: ExportSize, filename: string) {
  const blob = new Blob([standaloneMarkup(svg, size)], { type: 'image/svg+xml' })
  const url = URL.createObjectURL(blob)
  save(url, `${filename}.svg`)
  URL.revokeObjectURL(url)
}

export function downloadPng(svg: SVGSVGElement, size: ExportSize, filename: string) {
  const img = new Image()
  img.onload = () => {
    const canvas = document.createElement('canvas')
    canvas.width = size.width * PNG_SCALE
    canvas.height = size.height * PNG_SCALE
    const ctx = canvas.getContext('2d')
    if (!ctx) return
    ctx.drawImage(img, 0, 0, canvas.width, canvas.height)
    canvas.toBlob((blob) => {
      if (!blob) return
      const url = URL.createObjectURL(blob)
      save(url, `${filename}.png`)
      URL.revokeObjectURL(url)
    }, 'image/png')
  }
  img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(standaloneMarkup(svg, size))
}
