from pydantic import BaseModel


class LoginIn(BaseModel):
    username: str
    password: str


class RegisterIn(BaseModel):
    username: str
    password: str


class ExpenseTypeIn(BaseModel):
    code: str
    name: str
    category: str = ""
    description: str = ""
    enabled: bool = True


class RuleIn(BaseModel):
    attach_key: str
    attach_name: str
    min_count: int = 1
    allow_later: bool = False
    require_upload: bool = False
    depends_on: str = "none"


class CheckCreateIn(BaseModel):
    employee_name: str
    dept: str = ""
    scene: str = "individual"
    invoice_type: str = "digital"
    amount_cents: int = 0
    trip_days: int = 0
    hotel_nights: int = 0
    people: int = 1
    note: str = ""
    expense_type_codes: list[str]


class SettingsIn(BaseModel):
    name: str | None = None
    hotel_limit_cents: int | None = None
    meal_limit_cents: int | None = None
    entertainment_limit_cents: int | None = None
    days_check_enabled: bool | None = None
