from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()

class DetectedObject(Base):
    __tablename__ = "objects"

    id = Column(Integer, primary_key=True, index=True)
    image_path = Column(String, nullable=False)
    crop_path = Column(String, nullable=False)
    x1 = Column(Integer, nullable=False)
    y1 = Column(Integer, nullable=False)
    x2 = Column(Integer, nullable=False)
    y2 = Column(Integer, nullable=False)
    class_name = Column(String, nullable=False, index=True)
    confidence = Column(Float, nullable=False)
    encoder_version = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

def get_engine(db_url: str = "sqlite:///artifacts/objects.db"):
    return create_engine(db_url, connect_args={"check_same_thread": False})

def init_db(db_url: str = "sqlite:///artifacts/objects.db"):
    engine = get_engine(db_url)
    Base.metadata.create_all(bind=engine)
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)
