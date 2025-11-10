import React from 'react';
import MapView from '../components/MapView.jsx';
import AlertPanel from '../components/AlertPanel.jsx';

export default function Dashboard() {
return (
<div className="page">
<MapView />
<AlertPanel />
</div>
);
}