export interface PortalInfo {
  company_name: string;
  expense_types: { id: number; code: string; name: string }[];
}

export interface AttachmentRule {
  attach_key: string;
  attach_name: string;
  min_count: number;
  allow_later: boolean;
  require_upload: boolean;
  depends_on: "none" | "nights" | "people" | "days";
}

export interface ExpenseType {
  id: number;
  code: string;
  name: string;
  rules: AttachmentRule[];
}

export interface CheckItem {
  id: number;
  expense_type_id?: number;
  expense_type_name?: string;
  attach_key: string;
  attach_name: string;
  min_count: number;
  required?: number;
  allow_later: boolean;
  require_upload: boolean;
  depends_on: "none" | "nights" | "people" | "days";
  present_count: number;
  note: string;
  exception_owner: string;
}

export interface CheckAttachment {
  id: number;
  attach_key: string;
  thumb_url: string | null;
  file_url?: string | null;
  ocr_status?: "pending" | "ok" | "failed" | "skipped";
  invoice_no?: string | null;
  invoice_date?: string | null;
  invoice_amount_cents?: number | null;
  buyer_name?: string | null;
  seller_name?: string | null;
}

export interface UploadedAttachment {
  id: number;
  thumb_url: string;
  file_url?: string | null;
  ocr_status: "pending" | "ok" | "failed" | "skipped";
  invoice_no: string | null;
  invoice_date: string | null;
  invoice_amount_cents: number | null;
  buyer_name: string | null;
  seller_name: string | null;
}

export interface CheckDetail {
  id: number;
  employee_name: string;
  dept: string;
  amount_cents: number;
  note?: string;
  status: "draft" | "passed" | "returned" | "pending";
  ticket_no: string | null;
  trip_days: number;
  hotel_nights: number;
  people: number;
  items: CheckItem[];
  attachments: CheckAttachment[];
}

export interface EvaluateResult {
  check_id?: number;
  status: "draft" | "passed" | "returned" | "pending";
  ticket_no?: string;
  items?: CheckItem[];
  missing: {
    attach_key: string;
    attach_name: string;
    required: number;
    present: number;
    reason: string;
  }[];
  exceptions: { attach_key: string; attach_name: string; reason: string }[];
  warnings: { code: string; message: string }[];
}

export interface AdminCheckRow {
  id: number;
  employee_name: string;
  dept: string;
  amount_cents: number;
  status: "draft" | "passed" | "returned";
  review_status: "none" | "approved" | "returned";
  ticket_no: string | null;
  attachment_count?: number;
  created_at: string;
}

export interface AdminStats {
  checks: number;
  passed: number;
  returned: number;
  ticket_compare?: {
    with_ticket: { total: number; returned: number; rate: number };
    without_ticket: { total: number; returned: number; rate: number };
  };
  top_missing: { attach_key: string; attach_name?: string; count: number }[];
}

export interface PortalLink {
  url: string;
}

export interface TicketSnapshot {
  ticket_no: string;
  company: string;
  employee: string;
  dept: string;
  amount_cents: number;
  note?: string;
  expense_type_name: string;
  verify_code?: string;
  created_at: string;
  items: {
    attach_key: string;
    attach_name: string;
    expense_type_name: string;
    present_count: number;
    min_count: number;
    required?: number;
  }[];
  warnings: { code: string; message: string }[];
  exceptions: { attach_key: string; attach_name: string; reason: string }[];
}

export interface AdminAttachment {
  id: number;
  attach_key: string;
  attach_name: string;
  thumb_url: string;
  file_url: string;
  invoice_no?: string | null;
  invoice_date?: string | null;
  invoice_amount_cents?: number | null;
  buyer_name?: string | null;
  seller_name?: string | null;
}
