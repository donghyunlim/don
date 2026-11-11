import test from "node:test";
import assert from "node:assert/strict";
import { filterByStatus } from "./filter.js";

const orders = [
  { id: "A-1", status: "paid" },
  { id: "A-2", status: "shipped" },
];

test("상태로 거른다", () => {
  assert.deepEqual(filterByStatus(orders, "paid").map((o) => o.id), ["A-1"]);
});

test("상태가 비면 전체를 돌려준다", () => {
  assert.equal(filterByStatus(orders, "").length, 2);
});
