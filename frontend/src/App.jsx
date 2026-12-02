import React, { useEffect, useState } from 'react'
import { get } from './api'
import { Bars, LineChart } from './ui'

// Every country is a dot; only the chosen ones are labelled so real data stays readable.
function Scatter({ points: given, xLabel, yLabel, picked }) {
  const points = given.filter((p) => p.x > 0)
  if (!points.length) return <p className="sub">No country reports both values.</p>
  const shown = (p) => picked.includes(p.country)
  const few = points.length <= 20
  const W = 720, H = 300, pad = 46
  const lx = points.map((p) => Math.log10(p.x)), ys = points.map((p) => p.y)
  const x0 = Math.min(...lx), x1 = Math.max(...lx), y0 = Math.min(...ys), y1 = Math.max(...ys)
  const sx = (v) => pad + ((Math.log10(v) - x0) / (x1 - x0 || 1)) * (W - pad - 12)
  const sy = (v) => H - pad + 14 - ((v - y0) / (y1 - y0 || 1)) * (H - pad - 4)
  return (
    <svg viewBox={`0 0 ${W} ${H}`} style={{ width: '100%', height: 'auto' }} role="img" aria-label={`${yLabel} against ${xLabel}`}>
      <text x={W / 2} y={H - 4} fontSize="11" textAnchor="middle" fill="#5d6b62">{xLabel} (log scale)</text>
      <text x="12" y="12" fontSize="11" fill="#5d6b62">{yLabel}</text>
      {[...points.filter((p) => !shown(p)), ...points.filter(shown)].map((p) => (
        <g key={p.country}>
          <circle cx={sx(p.x)} cy={sy(p.y)} r={shown(p) ? 5 : 3.5} fill={shown(p) ? '#c0672c' : '#2f6f4f'} fillOpacity={shown(p) ? 1 : 0.45}>
            <title>{p.country}</title>
          </circle>
          {(few || shown(p)) && <text x={sx(p.x) + 7} y={sy(p.y) + 4} fontSize="10" fill="#1c2a22"
            textAnchor={sx(p.x) > W - 110 ? 'end' : 'start'} dx={sx(p.x) > W - 110 ? -14 : 0}>{p.country}</text>}
        </g>
      ))}
    </svg>
  )
}

export default function App() {
  const [meta, setMeta] = useState(null)
  const [indicator, setIndicator] = useState('life_expectancy')
  const [picked, setPicked] = useState([])
  const [series, setSeries] = useState([])
  const [scatter, setScatter] = useState({ points: [] })
  const [movers, setMovers] = useState({ movers: [] })
  const [error, setError] = useState('')

  useEffect(() => {
    get('/meta').then((m) => { setMeta(m); setPicked(m.default_countries) }).catch((e) => setError(e.message))
  }, [])

  useEffect(() => {
    if (!meta) return
    // Compare the first and last years in which this indicator is widely reported.
    const [start, end] = meta.indicators.find((i) => i.key === indicator).years
    if (picked.length) get(`/series?indicator=${indicator}&countries=${encodeURIComponent(picked.join(','))}`).then((r) => setSeries(r.series))
    else setSeries([])
    get(`/movers?indicator=${indicator}&start=${start}&end=${end}`).then((r) => setMovers({ ...r, start, end }))
  }, [meta, indicator, picked])

  useEffect(() => {
    get('/scatter?x=gdp_per_capita&y=life_expectancy').then(setScatter).catch((e) => setError(e.message))
  }, [])

  if (error) return <div className="page"><p className="error">{error}</p></div>
  if (!meta) return <div className="page"><p>Loading...</p></div>
  const label = meta.indicators.find((i) => i.key === indicator).label
  const left = (r, n) => (r.total > n ? ` ${r.total - n} of ${r.total} countries are left out because a value is missing.` : '')
  const toggle = (c) => setPicked((p) => (p.includes(c) ? p.filter((x) => x !== c) : [...p, c].slice(-6)))

  return (
    <div className="page">
      <h1>World Development Dashboard</h1>
      <p className="sub">Income, health and energy by country, {meta.years[0]} to {meta.years[1]}.</p>
      {meta.is_sample
        ? <p className="banner">Invented sample data for fictional countries. Run scripts/fetch_worldbank.py to load real World Bank figures.</p>
        : <p className="sub">Source: World Bank Open Data (World Development Indicators), CC BY 4.0. Not every country reports every indicator every year.</p>}
      <div className="card">
        <div className="row">
          <label>Indicator <select value={indicator} onChange={(e) => setIndicator(e.target.value)}>
            {meta.indicators.map((i) => <option key={i.key} value={i.key}>{i.label}</option>)}
          </select></label>
          <label>Add country <select value="" onChange={(e) => e.target.value && toggle(e.target.value)}>
            <option value="">Choose...</option>
            {meta.countries.filter((c) => !picked.includes(c)).map((c) => <option key={c}>{c}</option>)}
          </select></label>
        </div>
        <div className="row">{picked.map((c) => <button key={c} className="ghost" onClick={() => toggle(c)}>{c} x</button>)}</div>
        <LineChart series={series.map((s) => ({ name: s.country, points: s.points }))} yLabel={label} />
      </div>
      <div className="grid">
        <div className="card"><h2>Biggest increases{movers.start ? `, ${movers.start} to ${movers.end}` : ''}</h2>
          {movers.movers.length
            ? <Bars rows={movers.movers.map((m) => ({ label: m.country, value: m.change_percent }))} format={(v) => `${v.toFixed(0)}%`} />
            : <p className="sub">Not enough countries report this indicator in both years.</p>}
          {movers.movers.length > 0 && <p className="sub">{label}.{left(movers, movers.compared)}</p>}
        </div>
        <div className="card"><h2>Wealth and life expectancy{scatter.year ? `, ${scatter.year}` : ''}</h2>
          <Scatter points={scatter.points} picked={picked} xLabel="GDP per capita" yLabel="Life expectancy" />
          {scatter.points.length > 0 && <p className="sub">Chosen countries are labelled; hover a dot for its name.{left(scatter, scatter.points.length)}</p>}
        </div>
      </div>
    </div>
  )
}
