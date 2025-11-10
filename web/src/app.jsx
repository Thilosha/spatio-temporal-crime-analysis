import React from 'react';
import MapView from './components/MapView.jsx';
import TimeBar from './components/TimeBar.jsx';
import ForecastChart from './components/ForecastChart.jsx';
import AlertPanel from './components/AlertPanel.jsx';

export default function App() {
return (
<div className="app">
<header className="topbar">
<h1>Risk Maps</h1>
</header>
<main className="layout">
<section className="mapcol">
<MapView />
</section>
<section className="sidecol">
<TimeBar />
<ForecastChart />
<AlertPanel />
</section>
</main>
</div>
);
}