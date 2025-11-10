import React, { useEffect, useState } from 'react';
import { getAlerts } from '../services/api';

export default function AlertPanel() {
const [alerts, setAlerts] = useState([]);

useEffect(() => {
getAlerts().then((r) => {
const feats = r.features || [];
setAlerts(feats.slice(0, 20));
});
}, []);

return (
<div className="panel">
<h3>Alerts</h3>
{alerts.map((f, i) => (
<div key={i}>
{f.properties?.category} score={f.properties?.severity}
</div>
))}
</div>
);
}