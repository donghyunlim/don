export function filterByStatus(orders, status) {
  return status ? orders.filter((o) => o.status === status) : orders;
}

export function filterByDate(orders, from, to) {
  return orders.filter((o) => (!from || o.date >= from) && (!to || o.date <= to));
}
