import { ORDERS } from "./orders.js";
import { filterByStatus, filterByDate } from "./filter.js";

const rows = document.getElementById("rows");
const status = document.getElementById("status");
const from = document.getElementById("from");
const to = document.getElementById("to");

function render() {
  const list = filterByDate(filterByStatus(ORDERS, status.value), from.value, to.value);
  rows.innerHTML = list
    .map((o) => `<tr><td>${o.id}</td><td>${o.date}</td><td>${o.customer}</td><td>${o.status}</td><td>${o.amount.toLocaleString()}</td></tr>`)
    .join("");
}

for (const el of [status, from, to]) el.addEventListener("change", render);
render();
