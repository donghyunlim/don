// 날짜 입력 공통 컴포넌트. 운영 콘솔의 날짜 입력은 라벨과 지우기 버튼이 붙은 이 모양으로 통일한다.
export function createDateField({ label, onChange }) {
  const wrap = document.createElement("label");
  wrap.className = "date-field";
  wrap.append(label);

  const input = document.createElement("input");
  input.type = "date";

  const clear = document.createElement("button");
  clear.type = "button";
  clear.textContent = "지우기";

  const emit = () => onChange(input.value);
  input.addEventListener("change", emit);
  clear.addEventListener("click", () => {
    input.value = "";
    emit();
  });

  wrap.append(input, clear);
  return wrap;
}
