import React, { useEffect, useState } from 'react';
import { getForecastTract } from '../services/api';

export default function ForecastChart() {
const [rows, setRows] = useState([]);

useEffect(() => {
getForecastTract().then((r) => {
const arr = r.predictions || [];
setRows(arr.slice(0, 30));
});
}, []);

return (
<div className="panel">
<h3>Forecast (sample)</h3>
<div style={{ maxHeight: 240, overflow: 'auto' }}>
{rows.map((r, i) => (
<div key={i}>
{r.tract || ''} {r.t} yhat={r.yhat}
</div>
))}
</div>
</div>
);
}