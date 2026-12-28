import { describe, expect, it } from "vitest";
import { centsToYuan, checkStatusText, missingCountText } from "./format";

describe("format", () => {
  it("金额分转元保留两位", () => {
    expect(centsToYuan(0)).toBe("0.00");
    expect(centsToYuan(123456)).toBe("1,234.56");
  });

  it("单据状态中文", () => {
    expect(checkStatusText("passed")).toBe("通过");
    expect(checkStatusText("draft")).toBe("待提交");
    expect(checkStatusText("unknown")).toBe("未知");
  });

  it("缺项计数文案", () => {
    expect(missingCountText(0)).toBe("材料齐全");
    expect(missingCountText(3)).toBe("还缺 3 项材料");
  });
});
