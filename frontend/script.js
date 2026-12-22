const $ = id => document.getElementById(id)
const number = n => n == null ? '—' : n.toLocaleString('en-IN', {minimumFractionDigits:2, maximumFractionDigits:2})
const money = n => '₹' + number(n)
const mint = '#61e6ba', blue = '#84adff', gold = '#ffbe7b'

function cards(id, values) {
  $(id).replaceChildren(...values.map(([label,value,style='']) => {
    const card = document.createElement('div')
    card.className = 'card ' + style
    const title = document.createElement('small')
    title.textContent = label
    card.append(title, value)
    return card
  }))
}

function table(id, headings, rows) {
  const grid = document.createElement('table')
  ;[headings,...rows].forEach((values,i) => {
    const row = grid.insertRow()
    values.forEach(value => {
      const cell = document.createElement(i ? 'td' : 'th')
      cell.textContent = value
      row.append(cell)
    })
  })
  $(id).replaceChildren(grid)
}

function plot(id, traces, labels, boundary) {
  const step = Math.ceil(labels.length / (innerWidth < 600 ? 4 : 8))
  const ticks = labels.map((_,i)=>i).filter(i=>i%step===0)
  for (const trace of traces) {
    trace.text = trace.x.map(i => labels[i])
    trace.hovertemplate = '%{text} · ₹%{y:,.2f}<extra>%{fullData.name}</extra>'
    trace.mode = 'lines'
  }
  Plotly.react(id, traces, {
    height:360, margin:{t:20,r:16,b:46,l:58}, paper_bgcolor:'transparent',
    plot_bgcolor:'transparent', font:{color:'#a0b1c3'}, hovermode:'closest',
    legend:{orientation:'h',y:1.14}, yaxis:{gridcolor:'#243240',zeroline:false},
    xaxis:{tickvals:ticks,ticktext:ticks.map(i=>labels[i]),showgrid:false},
    shapes:boundary == null ? [] : [{type:'line',xref:'x',yref:'paper',
      x0:boundary,x1:boundary,y0:0,y1:1,line:{color:'#a0b1c3',width:1,dash:'dot'}}]
  }, {responsive:true,displaylogo:false})
}

function render(d) {
  const f=d.forecast, e=d.evaluation, t=d.indicators.at(-1)
  $('identity').textContent = d.company + ' · ' + d.ticker
  $('date').textContent = 'Adjusted daily prices through ' + d.as_of + ' · Yahoo Finance'
  $('interval').textContent = 'Last 120 sessions · ' + f.interval
  cards('summary', [['Latest close',money(d.latest)],['Final median',money(f.final)],
    ['Expected change',(f.change>0?'+':'')+number(f.change)+'%',f.change<0?'down':'up'],['RSI (14)',number(t.rsi)]])
  cards('technical', ['rsi','macd','signal','sma20','sma50','ema20'].map(k=>[k.toUpperCase(),number(t[k])]))
  $('comparison').textContent = e.origins + ' chronological windows · Chronos MAE is ' +
    (e.mae_improvement===0 ? 'equal to the baseline.' : money(Math.abs(e.mae_improvement)) +
    (e.mae_improvement>0?' below':' above') + ' the last-price baseline.')
  table('scores',['Model','MAE','RMSE','MAPE'],[['Chronos-Bolt',e.chronos],['Last price',e.naive]]
    .map(([label,m])=>[label,money(m.mae),money(m.rmse),number(m.mape)+'%']))
  $('insights').textContent = d.analysis
  table('rows',['Session','Q10','Q50','Q90'],f.rows.map(r=>[r.session,money(r.q10),money(r.q50),money(r.q90)]))
  $('results').hidden=false
  if (!window.Plotly) {
    for (const id of ['chart','backtest']) $(id).textContent='Chart unavailable. Check access to cdn.plot.ly and reload.'
    return
  }
  const past=d.history.slice(-120), end=past.length-1
  const future=(key,name,color)=>({name,x:[end,...f.rows.map(r=>end+r.session)],
    y:[d.latest,...f.rows.map(r=>r[key])],line:{color,width:key==='q50'?2:1}})
  plot('chart',[
    {name:'Close',x:past.map((_,i)=>i),y:past.map(r=>r.close),line:{color:blue}},
    future('q10','Q10','#358474'),
    {...future('q90','Q90','#358474'),fill:'tonexty',fillcolor:'rgba(97,230,186,.16)'},
    future('q50','Median',mint)
  ],[...past.map(r=>r.date),...f.rows.map(r=>'Session '+r.session)],end)
  plot('backtest',['actual','chronos','naive'].map((key,i)=>({
    name:['Actual','Chronos','Last price'][i],x:e.rows.map((_,j)=>j),
    y:e.rows.map(r=>r[key]),line:{color:[blue,mint,gold][i],dash:i===2?'dot':'solid'}
  })),e.rows.map(r=>r.date))
}

document.querySelectorAll('.examples button').forEach(button=>button.onclick=()=>{
  $('company').value=button.textContent
  $('company').focus()
})

document.querySelector('form').onsubmit=async event=>{
  event.preventDefault()
  if ($('submit').disabled) return
  const controls=document.querySelectorAll('input,select,button')
  controls.forEach(c=>c.disabled=true)
  $('results').hidden=$('empty').hidden=true
  const status=$('status')
  status.className='busy'
  status.textContent='Fetching prices and running Chronos. The first model download can take several minutes.'
  try {
    const response=await fetch('/api/analyze',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({company:$('company').value.trim(),horizon:Number($('horizon').value)})})
    const data=await response.json()
    if (!response.ok) throw new Error(typeof data.detail==='string'?data.detail:'Check the company and horizon.')
    render(data)
    document.title = data.ticker + " | FinSight AI"
    status.textContent=''
  } catch(error) {
    status.textContent=error.message
    $('empty').hidden=false
  } finally {
    status.className=''
    controls.forEach(c=>c.disabled=false)
  }
}
