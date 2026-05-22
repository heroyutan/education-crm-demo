from .config import settings
from .database import Base, SessionLocal, engine
from .models import Course, User
from .security import hash_password


def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == settings.admin_username).first()
        if not admin:
            db.add(
                User(
                    username=settings.admin_username,
                    password_hash=hash_password(settings.admin_password),
                    full_name="系统管理员",
                )
            )
        if db.query(Course).count() == 0:
            db.add_all(
                [
                    Course(name="小学数学提升班", category="数学", price=1980, lesson_count=24),
                    Course(name="初中英语精品班", category="英语", price=2680, lesson_count=32),
                    Course(name="少儿编程入门", category="编程", price=3280, lesson_count=36),
                ]
            )
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    print("Database initialized.")

