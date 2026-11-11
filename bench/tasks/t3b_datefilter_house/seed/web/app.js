import { ORDERS } from "./orders.js";
import { filterByStatus } from "./filter.js";

const rows = document.getElementById("rows");
const status = document.getElementById("status");

function render() {
  const list = filterByStatus(ORDERS, status.value);
  rows.innerHTML = list
    .map((o) => `<tr><td>${o.id}</td><td>${o.date}</td><td>${o.customer}</td><td>${o.status}</td><td>${o.amount.toLocaleString()}</td></tr>`)
    .join("");
}

status.addEventListener("change", render);
render();
