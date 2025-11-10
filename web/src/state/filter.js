export function setHourOfWeek(setFilters, how) {
setFilters((prev) => ({ ...prev, how }));
}