import { pathToFileURL } from "node:url";
const out = { pass: false };
try {
  const m = await import(pathToFileURL(process.argv[2]).href);
  const O = [
    { id: "a", date: "2026-03-01", status: "paid" },
    { id: "b", date: "2026-03-10", status: "paid" },
    { id: "c", date: "2026-03-20", status: "shipped" },
    { id: "d", date: "2026-04-01", status: "paid" },
  ];
  const ids = (from, to) => m.filterByDate(O, from, to).map((o) => o.id).join("");
  const cases = {
    inclusive: ids("2026-03-10", "2026-03-20") === "bc",
    from_only: ids("2026-03-10", "") === "bcd",
    to_only: ids("", "2026-03-10") === "ab",
    none: ids("", "") === "abcd",
    status_kept: m.filterByStatus(O, "paid").length === 3,
  };
  out.cases = cases;
  out.pass = Object.values(cases).every(Boolean);
} catch (e) {
  out.error = String(e).slice(0, 200);
}
console.log(JSON.stringify(out));
