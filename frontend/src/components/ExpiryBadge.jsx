// Colour is never the only signal: every badge also carries text.
export default function ExpiryBadge({ item }) {
  const d = item.days_until_expiry
  let label
  if (item.status === 'no_date') label = 'No date'
  else if (d < 0) label = `Expired ${-d}d ago`
  else if (d === 0) label = 'Expires today'
  else if (d === 1) label = 'Expires tomorrow'
  else label = `${d} days left`
  return <span className={`badge ${item.status}`}>{label}</span>
}
