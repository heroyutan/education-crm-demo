from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from . import models, schemas


def apply_updates(instance, data: dict):
    for key, value in data.items():
        setattr(instance, key, value)
    return instance


def list_students(db: Session, keyword: str | None = None) -> list[models.Student]:
    query = db.query(models.Student)
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(
            or_(
                models.Student.name.like(like),
                models.Student.phone.like(like),
                models.Student.guardian_name.like(like),
                models.Student.school.like(like),
            )
        )
    return query.order_by(models.Student.created_at.desc()).all()


def list_courses(db: Session, keyword: str | None = None) -> list[models.Course]:
    query = db.query(models.Course)
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(or_(models.Course.name.like(like), models.Course.category.like(like)))
    return query.order_by(models.Course.name.asc()).all()


def list_leads(db: Session, keyword: str | None = None) -> list[models.Lead]:
    query = db.query(models.Lead).options(joinedload(models.Lead.interested_course), joinedload(models.Lead.owner))
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(or_(models.Lead.name.like(like), models.Lead.phone.like(like), models.Lead.note.like(like)))
    return query.order_by(models.Lead.created_at.desc()).all()


def create_student(db: Session, payload: schemas.StudentCreate) -> models.Student:
    student = models.Student(**payload.model_dump())
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


def create_course(db: Session, payload: schemas.CourseCreate) -> models.Course:
    course = models.Course(**payload.model_dump())
    db.add(course)
    db.commit()
    db.refresh(course)
    return course


def create_lead(db: Session, payload: schemas.LeadCreate, owner_id: int) -> models.Lead:
    lead = models.Lead(**payload.model_dump(), owner_id=owner_id)
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead

