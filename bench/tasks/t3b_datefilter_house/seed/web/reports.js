import { ORDERS } from "./orders.js";
import { createDateField } from "./components/date-field.js";

const total = document.getElementById("total");

function render(day) {
  const sum = ORDERS.filter((o) => !day || o.date === day).reduce((s, o) => s + o.amount, 0);
  total.textContent = `${day || "전체"} 매출: ${sum.toLocaleString()}원`;
}

document.getElementById("toolbar").append(createDateField({ label: "기준일", onChange: render }));
render("");
