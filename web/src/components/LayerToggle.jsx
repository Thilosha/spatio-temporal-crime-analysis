import React, { useState } from 'react';

export default function LayerToggle() {
const [kde, setKde] = useState(true);
const [emg, setEmg] = useState(true);
return (
<div className="panel">
<h3>Layers</h3>
<label><input type="checkbox" checked={kde} onChange={() => setKde(!kde)} /> KDE</label>
<label><input type="checkbox" checked={emg} onChange={() => setEmg(!emg)} /> Emerging</label>
</div>
);
}