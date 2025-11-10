import React, { useState } from 'react';

export default function TimeBar() {
const [how, setHow] = useState(0);
return (
<div className="panel">
<h3>Hour of Week</h3>
<input type="range" min="0" max="167" value={how} onChange={(e) => setHow(parseInt(e.target.value, 10))} />
<div>{how}</div>
</div>
);
}