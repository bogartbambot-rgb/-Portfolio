from test_portfolio import client, login, post, project
from sqlalchemy import select
from portfolio.models import Achievement, AwardImage, Project


def test_award_photo_lifecycle(client):
    login(client)
    data=dict(title='Test milestone', image='https://example.com/award.png',published='on')
    assert post(client,'/admin/achievements/new',data).status_code==303
    with client.app.state.sessions() as db:
        item=db.scalar(select(Achievement).where(Achievement.title=='Test milestone')); key=item.id
        assert db.get(AwardImage,key).url==data['image']
    assert data['image'] in client.get('/achievements').text
    assert data['image'] in client.get(f'/admin/achievements/{key}/edit').text
    assert post(client,f'/admin/achievements/{key}/edit',dict(data,published='')).status_code==303
    assert data['image'] not in client.get('/achievements').text
    assert post(client,f'/admin/achievements/{key}/edit',dict(data,image='')).status_code==303
    with client.app.state.sessions() as db: assert db.get(AwardImage,key) is None
    assert post(client,f'/admin/achievements/{key}/edit',data).status_code==303
    assert post(client,f'/admin/achievements/{key}/delete',{}).status_code==303
    with client.app.state.sessions() as db: assert db.get(AwardImage,key) is None


def test_digital_archive(client):
    login(client)
    data=project();data.update(title='Design sample',category='Digital',published='on')
    assert post(client,'/admin/projects/new',data).status_code==303
    html=client.get('/projects').text
    assert 'data-kind="digital"' in html and 'data-kind="technical"' in html
    assert 'id="project-dialog"' in html and 'gallery-dots' in html
    assert 'data-view="grid"' in html


def test_contact_and_resume_enhancements(client):
    assert 'id="contact-dialog"' in client.get('/contact').text
    assert 'method="post" action="/contact"' in client.get('/contact').text
    assert 'print-resume' in client.get('/resume').text
    assert 'quick-contact' in client.get('/').text


def test_non_destructive_award_table_upgrade(tmp_path):
    from portfolio.database import database, initialize
    from portfolio.models import Base, Admin, Resume
    engine,sessions=database('sqlite:///'+str(tmp_path/'old.db'))
    initialize(engine,sessions,True)
    AwardImage.__table__.drop(engine)
    with sessions.begin() as db:
        db.add(Admin(username='owner',password_hash='original'))
        db.get(Resume,1).summary='Retain existing content'
        db.add(Achievement(title='Existing award',published=True))
    initialize(engine,sessions,True)
    with sessions() as db:
        assert db.scalar(select(Admin)).password_hash=='original'
        assert db.get(Resume,1).summary=='Retain existing content'
        assert db.scalar(select(Achievement)).title=='Existing award'
        assert len(db.scalars(select(Project)).all())==2
        assert db.scalars(select(AwardImage)).all()==[]
    engine.dispose()



def test_decorative_diagonal_arrows_removed(client):
    from pathlib import Path
    from html import unescape
    root = Path(__file__).resolve().parents[1] / 'portfolio'
    for path in list((root / 'templates').glob('*.html')) + [root / 'static' / 'offline.html']:
        assert '\u2197' not in unescape(path.read_text(encoding='utf-8')), path.name
    for page in ('/', '/projects', '/skills', '/about', '/achievements', '/trainings', '/resume', '/contact', '/admin/login', '/static/offline.html', '/not-found'):
        assert '\u2197' not in unescape(client.get(page).text), page
    gallery = client.get('/projects').text
    assert 'aria-label="Previous project">←</button>' in gallery
    assert 'aria-label="Next project">→</button>' in gallery
    assert 'gallery-art-arrow' not in gallery
    assert 'aria-label="Back to top"' in client.get('/').text
    login(client)
    for page in ('/admin', '/admin/profile', '/admin/photo', '/admin/projects/new'):
        assert '\u2197' not in unescape(client.get(page).text), page


def test_centered_contact_modal_retains_form_and_accessibility(client):
    for path in ('/', '/contact'):
        html = client.get(path).text
        assert 'id="contact-dialog" class="portfolio-dialog contact-drawer" aria-labelledby="contact-dialog-title"' in html
        assert 'id="contact-dialog-title">Send me a message' in html
        assert 'aria-label="Close message form"' in html
        assert 'method="post" action="/contact" class="contact-form"' in html
        assert 'name="csrf"' in html
    css = client.get('/static/editorial.css?v=3.8.0').text
    js = client.get('/static/app.js?v=3.8.0').text
    assert '.contact-drawer{position:fixed;inset:0;margin:auto;' in css
    assert 'root.append(contactDialog)' in js
    assert 'contactDialog.showModal()' in js


def test_whole_section_fade_restored_with_accessibility(client):
    css = client.get('/static/editorial.css?v=3.8.0').text
    js = client.get('/static/app.js?v=3.8.0').text
    assert "site.querySelectorAll('.editorial-hero, .landing-strip, .public-main > .section')" in js
    assert "entry.target.classList.toggle('section-visible', entry.isIntersecting)" in js
    assert 'entry.intersectionRatio > 0.18' not in js
    assert 'section-motion-ready' in css and 'section-motion-ready' in js
    assert 'opacity:.38' in css and 'filter:blur(5px)' in css
    assert ':is(.section-visible,:focus-within)' in css
    assert '.one-page.section-motion-ready.effects-paused' in css
    assert 'opacity:1!important;transform:none!important;filter:none!important' in css
    assert 'root.append(projectDialog)' in js


def test_live_aurora_and_readable_marquee(client):
    html = client.get('/').text
    css = client.get('/static/editorial.css?v=3.8.0').text
    js = client.get('/static/app.js?v=3.8.0').text
    assert '<canvas class="particle-field" aria-hidden="true"></canvas>' in html
    assert 'folio-aurora-drift-a' in css and 'folio-aurora-drift-b' in css
    assert 'M-80 75Q260' not in css
    assert '--portrait-glow' in css and "data-theme='light'" in css
    assert 'letter-spacing:.045em' in css and 'white-space:nowrap' in css
    assert 'folio-marquee-pass 8s linear infinite' in css
    assert 'fine.matches ? 72 : 26' in js and 'fine.matches ? 1.75 : 1.25' in js
    assert 'background-suspended' in css and 'background-suspended' in js
    assert 'effects-paused' in css and 'prefers-reduced-motion:reduce' in css
