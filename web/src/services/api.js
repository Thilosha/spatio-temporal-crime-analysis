const API = import.meta.env.VITE_API_URL ? import.meta.env.VITE_API_URL : '/api';

export async function getKDE() {
const res = await fetch(${API}/hotspots/kde);
return res.json();
}

export async function getEmerging() {
const res = await fetch(${API}/hotspots/emerging);
return res.json();
}

export async function getForecastTract() {
const res = await fetch(${API}/forecast/tract);
return res.json();
}

export async function getAlerts() {
const res = await fetch(${API}/alerts);
return res.json();
}