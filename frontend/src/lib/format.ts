export function centsToYuan(cents: number): string {
  const fixed = (cents / 100).toFixed(2);
  const negative = fixed.startsWith("-");
  const [intPart, decPart] = (negative ? fixed.slice(1) : fixed).split(".");
  const grouped = intPart.replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  return `${negative ? "-" : ""}${grouped}.${decPart}`;
}

const STATUS_TEXT: Record<string, string> = {
  draft: "待提交",
  pending: "待确认",
  passed: "通过",
  returned: "已退回",
};

export function checkStatusText(status: string): string {
  return STATUS_TEXT[status] ?? "未知";
}

export function missingCountText(count: number): string {
  return count === 0 ? "材料齐全" : `还缺 ${count} 项材料`;
}
