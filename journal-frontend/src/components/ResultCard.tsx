import React from 'react'


type Props = {
data: any
}


export default function ResultCard({ data }: Props) {
if (!data) return null


return (
<div className="card" style={{ marginTop: '1rem' }}>
<div className="hstack" style={{ justifyContent: 'space-between' }}>
<div className="heading">Your Session</div>
<span className="badge">{data.tags?.join(' · ')}</span>
</div>


<hr />


<h3>Affirmation</h3>
<p className="quote">{data.affirmation}</p>


<h3>📝 Journal Prompts</h3>
<ul>
{data.prompts?.map((p: any) => (
<li key={p.title} style={{ marginBottom: 8 }}>
<b>{p.title}:</b> {p.text}
</li>
))}
</ul>


<h3>1-Minute Practice</h3>
<p>{data.minute_practice}</p>


<h3>Angel Number</h3>
<p>
<b>{data.angel_number?.number}</b> — {data.angel_number?.meaning}
</p>
<small className="subtle">{data.angel_number?.why_this_fits}</small>
</div>
)
}