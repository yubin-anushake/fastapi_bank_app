from db.database import SessionLocal
from model.user_model import User

db = SessionLocal()

user = db.query(User).filter(User.email=="yubin@gmail.com").first()

print(user.role)