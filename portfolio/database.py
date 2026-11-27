from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import make_url
from pathlib import Path
from .models import Base, Profile, Project, Skill, Portrait, Resume, AppUpdate

def database(url):
    parsed = make_url(url)
    if parsed.get_backend_name() not in ('mysql','sqlite'):
        raise ValueError('Use a mysql+pymysql or sqlite DATABASE_URL.')
    kwargs = {'pool_pre_ping': True}
    if parsed.get_backend_name() == 'sqlite':
        kwargs['connect_args'] = {'check_same_thread': False}
    else:
        kwargs['pool_recycle'] = 280
    engine = create_engine(url, **kwargs)
    return engine, sessionmaker(engine, expire_on_commit=False)

def initialize(engine, sessions, demo=False):
    Base.metadata.create_all(engine)
    with sessions.begin() as db:
        existing = db.get(Profile, 1)
        # Apply the requested personalization once; subsequent owner edits/removals persist.
        if db.get(AppUpdate, 'personalization-v2.1') is None:
            photo = Path(__file__).resolve().parent / 'assets' / 'owner-portrait.jpg'
            db.merge(Portrait(id=1, image=photo.read_bytes()))
            if existing is not None and existing.headline.rstrip('.') == 'Python developer & problem solver':
                existing.headline = 'Computer Engineering student'
            db.add(AppUpdate(key='personalization-v2.1'))
        # v3.2 installs the requested formal portrait once, including existing databases.
        if db.get(AppUpdate, 'formal-portrait-v3.2') is None:
            photo = Path(__file__).resolve().parent / 'assets' / 'owner-portrait.jpg'
            db.merge(Portrait(id=1, image=photo.read_bytes()))
            db.add(AppUpdate(key='formal-portrait-v3.2'))
        if db.get(Resume, 1) is None:
            db.add(Resume(id=1))
        if existing is not None:
            if existing.name == "Your Name": existing.name = "John Gabriel Baguio"
            return
        db.add(Profile(id=1))
        if demo:
            db.add_all([
                Project(title='CvSU QueueWise', category='Full-stack • PWA', description='A registrar request portal designed around document tracking, scheduling, and organized request processing.', stack='Python, SQLite, PWA', accent='green', published=True, position=1),
                Project(title='MindTrack', category='Full-stack • Web app', description='A guidance counseling system supporting role-based workflows, assessment tracking, and counseling requests.', stack='React, Node.js, MySQL', accent='blue', published=True, position=2),
                Skill(name='Python', category='Languages', position=1), Skill(name='SQL', category='Languages', position=2), Skill(name='MySQL', category='Database', position=3), Skill(name='HTML / CSS', category='Frontend', position=4), Skill(name='Git', category='Tools', position=5),
            ])
