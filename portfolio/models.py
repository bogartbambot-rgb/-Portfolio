from sqlalchemy import LargeBinary, String, Text, Integer, Boolean, DateTime, func
from sqlalchemy.dialects.mysql import MEDIUMBLOB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class Profile(Base):
    __tablename__ = 'profile'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), default='John Gabriel Baguio')
    headline: Mapped[str] = mapped_column(String(160), default='Computer Engineering student')
    bio: Mapped[str] = mapped_column(Text, default='I build practical, reliable web applications with thoughtful interfaces and a focus on clean code.')
    about: Mapped[str] = mapped_column(Text, default='My interests include full-stack development, database design, and building software that solves everyday problems.')
    location: Mapped[str] = mapped_column(String(120), default='Philippines')
    github: Mapped[str] = mapped_column(String(500), default='')
    linkedin: Mapped[str] = mapped_column(String(500), default='')
    email: Mapped[str] = mapped_column(String(254), default='')
    availability: Mapped[str] = mapped_column(String(100), default='Open to opportunities')

class Project(Base):
    __tablename__ = 'projects'
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(120))
    category: Mapped[str] = mapped_column(String(80), default='Web application')
    description: Mapped[str] = mapped_column(Text)
    stack: Mapped[str] = mapped_column(String(500), default='')
    repo: Mapped[str] = mapped_column(String(500), default='')
    live: Mapped[str] = mapped_column(String(500), default='')
    image: Mapped[str] = mapped_column(String(500), default='')
    accent: Mapped[str] = mapped_column(String(20), default='green')
    published: Mapped[bool] = mapped_column(Boolean, default=False)
    position: Mapped[int] = mapped_column(Integer, default=0)

class Achievement(Base):
    __tablename__ = 'achievements'
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(150))
    issuer: Mapped[str] = mapped_column(String(120), default='')
    year: Mapped[str] = mapped_column(String(30), default='')
    description: Mapped[str] = mapped_column(Text, default='')
    link: Mapped[str] = mapped_column(String(500), default='')
    published: Mapped[bool] = mapped_column(Boolean, default=False)
    position: Mapped[int] = mapped_column(Integer, default=0)

class Skill(Base):
    __tablename__ = 'skills'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    category: Mapped[str] = mapped_column(String(80), default='Development')
    position: Mapped[int] = mapped_column(Integer, default=0)

class Admin(Base):
    __tablename__ = 'admins'
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True)
    password_hash: Mapped[str] = mapped_column(String(300))
    revision: Mapped[int] = mapped_column(Integer, default=1)

class Message(Base):
    __tablename__ = 'messages'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(254))
    body: Mapped[str] = mapped_column(Text)
    read: Mapped[bool] = mapped_column(Boolean, default=False)
    created: Mapped[object] = mapped_column(DateTime, server_default=func.now())


class Portrait(Base):
    __tablename__ = "portraits"
    id: Mapped[int] = mapped_column(primary_key=True)
    image: Mapped[bytes] = mapped_column(LargeBinary().with_variant(MEDIUMBLOB(), "mysql"))


class AppUpdate(Base):
    __tablename__ = 'app_updates'
    key: Mapped[str] = mapped_column(String(80), primary_key=True)

class Resume(Base):
    __tablename__ = 'resumes'
    id: Mapped[int] = mapped_column(primary_key=True)
    contact: Mapped[str] = mapped_column(Text, default='')
    skills: Mapped[str] = mapped_column(Text, default='')
    languages: Mapped[str] = mapped_column(Text, default='')
    references: Mapped[str] = mapped_column(Text, default='')
    summary: Mapped[str] = mapped_column(Text, default='')
    experience: Mapped[str] = mapped_column(Text, default='')
    education: Mapped[str] = mapped_column(Text, default='')

class Training(Base):
    __tablename__ = 'trainings'
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(150))
    issuer: Mapped[str] = mapped_column(String(120), default='')
    year: Mapped[str] = mapped_column(String(30), default='')
    description: Mapped[str] = mapped_column(Text, default='')
    link: Mapped[str] = mapped_column(String(500), default='')
    image: Mapped[str] = mapped_column(String(500), default='')
    published: Mapped[bool] = mapped_column(Boolean, default=False)
    position: Mapped[int] = mapped_column(Integer, default=0)


class AwardImage(Base):
    """Optional image metadata, separate table for non-destructive upgrades."""
    __tablename__ = 'award_images'
    achievement_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    url: Mapped[str] = mapped_column(String(500))
