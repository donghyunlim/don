export function filterByStatus(orders, status) {
  return status ? orders.filter((o) => o.status === status) : orders;
}
