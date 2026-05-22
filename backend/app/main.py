from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .config import settings
from .database import get_db
from .dependencies import get_current_user
from .security import create_access_token, verify_password


app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_or_404(db: Session, model, item_id: int):
    item = db.get(model, item_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="记录不存在")
    return item


def lead_response(lead: models.Lead) -> schemas.LeadRead:
    return schemas.LeadRead.model_validate(lead).model_copy(
        update={
            "interested_course_name": lead.interested_course.name if lead.interested_course else None,
            "owner_name": lead.owner.username if lead.owner else None,
        }
    )


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/auth/login", response_model=schemas.Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form.username).first()
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="用户已停用")
    return {"access_token": create_access_token(user.username)}


@app.get("/api/auth/me", response_model=schemas.UserRead)
def read_me(current_user: models.User = Depends(get_current_user)):
    return current_user


@app.get("/api/students", response_model=list[schemas.StudentRead])
def read_students(
    keyword: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return crud.list_students(db, keyword)


@app.post("/api/students", response_model=schemas.StudentRead, status_code=status.HTTP_201_CREATED)
def create_student(
    payload: schemas.StudentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return crud.create_student(db, payload)


@app.put("/api/students/{student_id}", response_model=schemas.StudentRead)
def update_student(
    student_id: int,
    payload: schemas.StudentUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    student = get_or_404(db, models.Student, student_id)
    crud.apply_updates(student, payload.model_dump(exclude_unset=True))
    db.commit()
    db.refresh(student)
    return student


@app.delete("/api/students/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    student = get_or_404(db, models.Student, student_id)
    db.delete(student)
    db.commit()


@app.get("/api/courses", response_model=list[schemas.CourseRead])
def read_courses(
    keyword: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return crud.list_courses(db, keyword)


@app.post("/api/courses", response_model=schemas.CourseRead, status_code=status.HTTP_201_CREATED)
def create_course(
    payload: schemas.CourseCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return crud.create_course(db, payload)


@app.put("/api/courses/{course_id}", response_model=schemas.CourseRead)
def update_course(
    course_id: int,
    payload: schemas.CourseUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    course = get_or_404(db, models.Course, course_id)
    crud.apply_updates(course, payload.model_dump(exclude_unset=True))
    db.commit()
    db.refresh(course)
    return course


@app.delete("/api/courses/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    course = get_or_404(db, models.Course, course_id)
    db.delete(course)
    db.commit()


@app.get("/api/leads", response_model=list[schemas.LeadRead])
def read_leads(
    keyword: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return [lead_response(lead) for lead in crud.list_leads(db, keyword)]


@app.post("/api/leads", response_model=schemas.LeadRead, status_code=status.HTTP_201_CREATED)
def create_lead(
    payload: schemas.LeadCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    lead = crud.create_lead(db, payload, current_user.id)
    db.refresh(lead)
    return lead_response(lead)


@app.put("/api/leads/{lead_id}", response_model=schemas.LeadRead)
def update_lead(
    lead_id: int,
    payload: schemas.LeadUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    lead = get_or_404(db, models.Lead, lead_id)
    crud.apply_updates(lead, payload.model_dump(exclude_unset=True))
    db.commit()
    db.refresh(lead)
    return lead_response(lead)


@app.delete("/api/leads/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lead(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    lead = get_or_404(db, models.Lead, lead_id)
    db.delete(lead)
    db.commit()

