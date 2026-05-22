from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserRead(BaseModel):
    id: int
    username: str
    full_name: str | None = None

    model_config = ConfigDict(from_attributes=True)


class StudentBase(BaseModel):
    name: str
    phone: str
    guardian_name: str | None = None
    age: int | None = None
    school: str | None = None
    status: str = "potential"
    remark: str | None = None


class StudentCreate(StudentBase):
    pass


class StudentUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None
    guardian_name: str | None = None
    age: int | None = None
    school: str | None = None
    status: str | None = None
    remark: str | None = None


class StudentRead(StudentBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CourseBase(BaseModel):
    name: str
    category: str | None = None
    price: Decimal = Decimal("0")
    lesson_count: int = 1
    is_active: bool = True
    description: str | None = None


class CourseCreate(CourseBase):
    pass


class CourseUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    price: Decimal | None = None
    lesson_count: int | None = None
    is_active: bool | None = None
    description: str | None = None


class CourseRead(CourseBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LeadBase(BaseModel):
    name: str
    phone: str
    interested_course_id: int | None = None
    source: str = "online"
    status: str = "new"
    next_follow_up_at: datetime | None = None
    note: str | None = None


class LeadCreate(LeadBase):
    pass


class LeadUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None
    interested_course_id: int | None = None
    source: str | None = None
    status: str | None = None
    next_follow_up_at: datetime | None = None
    note: str | None = None


class LeadRead(LeadBase):
    id: int
    owner_id: int | None = None
    interested_course_name: str | None = None
    owner_name: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

