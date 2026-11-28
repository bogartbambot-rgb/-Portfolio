import re, time
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from portfolio.app import create_app
from portfolio.models import Admin, Project, Message
from portfolio.security import hash_password, verify_password, valid_url

@pytest.fixture
def client(tmp_path):
    app=create_app('sqlite:///'+str(tmp_path/'test.db'),'test-secret-'*5,demo=True)
    with TestClient(app) as c:
        with app.state.sessions.begin() as db: db.add(Admin(username='admin',password_hash=hash_password('secure-password-123')))
        yield c

def token(c,path='/contact'):
    r=c.get(path); assert r.status_code==200
    return re.search(r'name="csrf" value="([^"]+)"',r.text).group(1)

def login(c):
    r=c.post('/admin/login',data={'csrf':token(c,'/admin/login'),'username':'admin','password':'secure-password-123'},follow_redirects=False)
    assert r.status_code==303

def post(c,path,data,from_path='/admin'):
    return c.post(path,data={'csrf':token(c,from_path),**data},follow_redirects=False)

def project(**changes):
    return dict(title='New Project',category='Web',description='An example project.',stack='Python, MySQL',accent='green',position='1',**changes)

def test_home_health(client):
    assert 'CvSU QueueWise' in client.get('/projects').text
    assert 'MindTrack' in client.get('/projects').text
    assert client.get('/health').json()['database']=='connected'
    assert client.get('/missing').status_code==404
    assert 'frame-ancestors' in client.get('/').headers['content-security-policy']

def test_private_routes(client):
    for p in ['/admin','/admin/projects','/admin/profile','/admin/messages','/admin/skills/new']:
        assert client.get(p,follow_redirects=False).headers['location']=='/admin/login'
    assert client.post('/admin/projects/new',data=project(),follow_redirects=False).status_code==303

def test_invalid_login_and_csrf(client):
    t=token(client,'/admin/login')
    assert client.post('/admin/login',data={'username':'admin','password':'bad','csrf':t}).status_code==401
    assert client.post('/admin/login',data={'username':'admin','password':'secure-password-123','csrf':'bad'}).status_code==403

def test_login_logout(client):
    login(client); assert 'Overview' in client.get('/admin').text
    assert post(client,'/admin/logout',{}).status_code==303
    assert client.get('/admin',follow_redirects=False).status_code==303

def test_project_crud_publish(client):
    login(client)
    assert post(client,'/admin/projects/new',project()).status_code==303
    assert 'New Project' not in client.get('/projects').text
    with client.app.state.sessions() as db: item_id=db.scalar(select(Project).where(Project.title=='New Project')).id
    assert post(client,f'/admin/projects/{item_id}/edit',project(published='on')).status_code==303
    assert 'New Project' in client.get('/projects').text
    assert post(client,f'/admin/projects/{item_id}/delete',{}).status_code==303
    assert 'New Project' not in client.get('/projects').text

def test_unsafe_and_invalid_project(client):
    login(client)
    assert post(client,'/admin/projects/new',project(repo='javascript:alert(1)')).status_code==422
    data=project(); data['title']=''; assert post(client,'/admin/projects/new',data).status_code==422
    data=project(); data['position']='-1'; assert post(client,'/admin/projects/new',data).status_code==422
    assert client.post('/admin/projects/new',data=project()).status_code==403
    assert client.get('/admin/projects/9999/edit').status_code==404

def test_profile(client):
    login(client)
    p=dict(name='Test Developer',headline='Build things',bio='My bio',about='My about',github='https://github.com/example',email='me@example.com')
    assert post(client,'/admin/profile',p).status_code==303
    html=client.get('/').text; assert 'Test Developer' in html and 'https://github.com/example' in html

def test_achievements_skills(client):
    login(client)
    assert post(client,'/admin/achievements/new',dict(title='Sample award',issuer='Example',published='on')).status_code==303
    assert post(client,'/admin/skills/new',dict(name='FastAPI',category='Backend')).status_code==303
    assert 'Sample award' in client.get('/achievements').text and 'FastAPI' in client.get('/about').text

def test_contact_and_inbox(client):
    data=dict(name='Visitor',email='visitor@example.com',body='A sufficiently long message.')
    assert post(client,'/contact',data,'/contact').status_code==303
    assert 'Message sent' in client.get('/contact').text
    assert 'A sufficiently long message.' not in client.get('/projects').text
    assert client.get('/admin/messages',follow_redirects=False).status_code==303
    login(client); assert data['body'] in client.get('/admin/messages').text
    with client.app.state.sessions() as db: item_id=db.scalar(select(Message)).id
    assert post(client,f'/admin/messages/{item_id}/read',{}).status_code==303
    with client.app.state.sessions() as db: assert db.get(Message,item_id).read
    assert post(client,f'/admin/messages/{item_id}/delete',{}).status_code==303
    assert data['body'] not in client.get('/admin/messages').text

def test_contact_validation_and_honeypot(client):
    assert post(client,'/contact',dict(name='',email='wrong',body='hi'),'/contact').status_code==422
    assert post(client,'/contact',dict(name='Bot',email='bot@example.com',body='Long bot message',website='spam'),'/contact').status_code==303
    with client.app.state.sessions() as db: assert db.scalar(select(Message)) is None
    assert client.post('/contact',data={'name':'x'}).status_code==403

def test_escaping(client):
    login(client)
    data=project(published='on'); data['title']='<script>alert(1)</script>'
    assert post(client,'/admin/projects/new',data).status_code==303
    assert '&lt;script&gt;alert(1)&lt;/script&gt;' in client.get('/projects').text
    assert '<script>alert(1)</script>' not in client.get('/projects').text

def test_rate_limit(client):
    t=token(client,'/admin/login')
    for i in range(8): assert client.post('/admin/login',data={'username':'admin','password':'bad','csrf':t}).status_code==401
    assert client.post('/admin/login',data={'username':'admin','password':'bad','csrf':t}).status_code==429

def test_security_helpers():
    hashed=hash_password('long-test-password'); assert verify_password('long-test-password',hashed)
    assert not verify_password('wrong',hashed)
    for value in ['javascript:alert(1)','https://','https://user:pass@example.com','https://example.com/a b','//example.com']:
        assert not valid_url(value)
    assert valid_url('https://github.com/example')

def test_session_revision_revocation(client):
    login(client)
    with client.app.state.sessions.begin() as db:
        user=db.scalar(select(Admin)); user.revision+=1
    assert client.get('/admin',follow_redirects=False).status_code==303

def test_large_form(client):
    assert client.post('/contact',data={'body':'a'*65000}).status_code==413


def test_dedicated_pages_and_one_page_home(client):
    assert 'John Gabriel Baguio' in client.get('/').text
    for path,section in [('/projects','work'),('/about','about'),('/achievements','achievements'),('/contact','contact')]:
        r=client.get(path); assert r.status_code==200 and f'id="{section}"' in r.text
        assert f'id="{section}"' in client.get('/').text
    assert 'Résumé content has not been added yet.' in client.get('/resume').text
    assert client.get('/manifest.webmanifest').json()['display']=='standalone'
    assert client.get('/sw.js').status_code==200
    assert client.get('/static/icon-512.png').status_code==200

def test_photo_upload_shared_and_remove(client):
    from PIL import Image
    from io import BytesIO
    buf=BytesIO(); Image.new('RGB',(80,100),'red').save(buf,format='PNG'); data=buf.getvalue()
    assert client.post('/admin/photo',content=data,headers={'content-type':'image/png'}).status_code==401
    assert client.get('/profile-photo').status_code==200
    login(client); t=token(client,'/admin/photo')
    headers={'content-type':'image/png','x-csrf-token':t}
    assert client.post('/admin/photo',content=data,headers={'content-type':'image/png'}).status_code==403
    assert client.post('/admin/photo',content=b'invalid',headers=headers).status_code==422
    assert client.post('/admin/photo',content=data,headers=headers).status_code==200
    for path in ['/about','/resume']: assert 'src="/profile-photo"' in client.get(path).text
    assert 'src="/hero-photo"' in client.get('/').text
    assert client.get('/profile-photo').headers['content-type']=='image/jpeg'
    assert post(client,'/admin/photo/remove',{},'/admin/photo').status_code==303
    assert client.get('/profile-photo').status_code==404


def test_personalized_resume_blank(client):
    from portfolio.models import Resume
    from pathlib import Path
    assert 'Computer Engineering student' in client.get('/').text
    assert 'Python developer &amp; problem solver.' not in client.get('/').text
    r=client.get('/resume'); assert r.status_code==200
    for label in ['Contact','Skills','Languages','References','Profile','Work experience','Education']:
        assert f'<h3>{label}</h3>' in r.text
    assert 'src="/profile-photo"' in r.text and 'src="/hero-photo"' in client.get('/').text
    assert client.get('/profile-photo').content == (Path(__file__).resolve().parents[1]/'portfolio/assets/owner-portrait.jpg').read_bytes()
    with client.app.state.sessions() as db:
        item=db.get(Resume,1)
        assert all(getattr(item,k)=='' for k in ['contact','skills','languages','references','summary','experience','education'])

def test_resume_admin_edit(client):
    assert client.get('/admin/resume',follow_redirects=False).headers['location']=='/admin/login'
    assert client.post('/admin/resume',data={'summary':'unauthorized'},follow_redirects=False).status_code==303
    login(client)
    assert client.post('/admin/resume',data={'summary':'bad'}).status_code==403
    assert post(client,'/admin/resume',{'summary':'a'*2501},'/admin/resume').status_code==422
    assert post(client,'/admin/resume',{'summary':'Example <script>','education':'Line 1\nLine 2'},'/admin/resume').status_code==303
    html=client.get('/resume').text
    assert 'Example &lt;script&gt;' in html and 'Line 1\nLine 2' in html
    assert post(client,'/admin/resume',{},'/admin/resume').status_code==303
    assert 'Résumé content has not been added yet.' in client.get('/resume').text

def test_upgrade_and_repeat_startup(tmp_path):
    from portfolio.database import database, initialize
    from portfolio.models import Base, Profile, Portrait, Resume, AppUpdate
    engine,sessions=database('sqlite:///'+str(tmp_path/'legacy.db'))
    Base.metadata.create_all(engine, tables=[t for t in Base.metadata.sorted_tables if t.name not in ('resumes','app_updates','trainings')])
    with sessions.begin() as db:
        db.add(Profile(id=1,name='Your Name',headline='Python developer & problem solver.',bio='Keep this bio'))
        db.add(Project(title='Keep project',description='Existing content'))
        db.add(Admin(username='admin',password_hash='existing hash'))
    initialize(engine,sessions,True)
    with sessions.begin() as db:
        p=db.get(Profile,1); assert p.name=='John Gabriel Baguio' and p.headline=='Computer Engineering student' and p.bio=='Keep this bio'
        assert db.scalar(select(Project)).title=='Keep project'
        assert db.scalar(select(Admin)).password_hash=='existing hash'
        assert db.get(Portrait,1).image and db.get(Resume,1).summary==''
        assert db.get(AppUpdate,'personalization-v2.1') is not None
        db.delete(db.get(Portrait,1)); p.headline='New custom role'; db.get(Resume,1).education='My future education'
    initialize(engine,sessions,True)
    with sessions() as db:
        assert db.get(Portrait,1) is None and db.get(Profile,1).headline=='New custom role'
        assert db.get(Resume,1).education=='My future education'
    engine.dispose()


def test_editorial_pages_and_cutout(client):
    from PIL import Image
    from io import BytesIO
    for path in ['/skills','/trainings']:
        assert client.get(path).status_code==200
    response=client.get('/hero-photo'); assert response.status_code==200
    assert Image.open(BytesIO(response.content)).mode=='RGBA'
    assert '/hero-photo' in client.get('/').text
    assert '/hero-photo' not in client.get('/resume').text
    assert 'editorial.css' in client.get('/sw.js').text
    assert client.get('/static/editorial.css').status_code==200
    login(client)
    assert post(client,'/admin/photo/remove',{},'/admin/photo').status_code==303
    assert client.get('/hero-photo').content==response.content
    assert '/hero-photo' in client.get('/').text
    assert 'src="/profile-photo"' not in client.get('/resume').text


def test_training_crud(client):
    from portfolio.models import Training
    assert client.get('/admin/trainings',follow_redirects=False).status_code==303
    login(client)
    data=dict(title='Example workshop',issuer='Example organizer',description='Training description',year='2026',link='https://example.com/certificate',image='https://example.com/photo.png')
    assert post(client,'/admin/trainings/new',data).status_code==303
    assert 'Example workshop' not in client.get('/trainings').text
    with client.app.state.sessions() as db: item_id=db.scalar(select(Training)).id
    assert post(client,f'/admin/trainings/{item_id}/edit',dict(data,published='on')).status_code==303
    assert 'Example workshop' in client.get('/trainings').text
    assert post(client,f'/admin/trainings/{item_id}/delete',{}).status_code==303
    assert 'Example workshop' not in client.get('/trainings').text


def test_home_photo_independent_of_formal_photo(client):
    from pathlib import Path
    from io import BytesIO
    from PIL import Image
    assets=Path(__file__).resolve().parents[1]/'portfolio/assets'
    original=client.get('/profile-photo').content
    casual=client.get('/hero-photo').content
    assert original==(assets/'owner-portrait.jpg').read_bytes()
    assert casual==(assets/'owner-home.png').read_bytes()
    assert 'src="/hero-photo"' in client.get('/').text
    assert 'src="/profile-photo"' in client.get('/resume').text
    login(client)
    buf=BytesIO(); Image.new('RGB',(50,50),'blue').save(buf,format='PNG')
    assert client.post('/admin/photo',content=buf.getvalue(),headers={'content-type':'image/png','x-csrf-token':token(client,'/admin/photo')}).status_code==200
    assert client.get('/profile-photo').content!=original
    assert client.get('/hero-photo').content==casual


def test_v32_portrait_upgrade_preserves_other_data(tmp_path):
    from pathlib import Path
    from portfolio.database import database, initialize
    from portfolio.models import Portrait, Resume, Profile, AppUpdate
    engine,sessions=database('sqlite:///'+str(tmp_path/'upgrade.db'))
    initialize(engine,sessions,True)
    with sessions.begin() as db:
        db.delete(db.get(AppUpdate,'formal-portrait-v3.2'))
        db.get(Portrait,1).image=b'old photo'
        db.get(Resume,1).education='Retain existing education'
        db.get(Profile,1).bio='Retain existing bio'
        db.add(Admin(username='owner',password_hash='existing hash'))
    initialize(engine,sessions,True)
    with sessions.begin() as db:
        assert db.get(Portrait,1).image==(Path(__file__).resolve().parents[1]/'portfolio/assets/owner-portrait.jpg').read_bytes()
        assert db.get(Resume,1).education=='Retain existing education'
        assert db.get(Profile,1).bio=='Retain existing bio'
        assert db.scalar(select(Admin)).password_hash=='existing hash'
        assert len(db.scalars(select(Project)).all())==2
        assert db.get(AppUpdate,'formal-portrait-v3.2') is not None
        db.get(Portrait,1).image=b'new owner edit'
    initialize(engine,sessions,True)
    with sessions() as db:
        assert db.get(Portrait,1).image==b'new owner edit'
    engine.dispose()


def test_marquee_preserves_all_given_names(client):
    html = client.get('/').text
    assert '<div class="hero-name-outline" aria-hidden="true"><span>Baguio John Gabriel</span></div>' in html
    login(client)
    data = dict(name='Solo', headline='Build things', bio='My bio', about='My about')
    assert post(client, '/admin/profile', data).status_code == 303
    assert '<div class="hero-name-outline" aria-hidden="true"><span>Solo</span></div>' in client.get('/').text


def test_one_page_section_order_and_anchor_links(client):
    html = client.get('/').text
    sections = ['home','about','work','skills','achievements','trainings','resume','contact']
    positions = [html.index(f'id="{section}"') for section in sections]
    nav = html.split('id="site-nav"', 1)[1].split('</nav>', 1)[0]
    nav_positions = [nav.index(f'data-section="{section}"') for section in sections[:-1]]
    assert nav_positions == sorted(nav_positions)
    assert '</section>\n<section id="about"' in html
    assert 'href="#about" aria-label="Explore about me"' in html
    assert positions == sorted(positions)
    for section in sections:
        assert html.count(f'id="{section}"') == 1
        assert f'href="#{section}" data-section="{section}"' in html
    assert 'href="#work">Explore work' in html
    assert 'href="#resume">Résumé' in html
    assert 'href="/#about" data-section="about"' in client.get('/projects').text
    assert 'id="home"' not in client.get('/resume').text
    ids = re.findall(r'\sid="([^" ]+)"', html)
    assert len(ids) == len(set(ids))


def test_one_page_contact_stays_on_contact_section(client):
    data = dict(name='Visitor', email='visitor@example.com', body='A valid message for the portfolio.', return_to='home')
    response = post(client, '/contact', data, '/')
    assert response.status_code == 303 and response.headers['location'] == '/#contact'
    html = client.get('/').text
    assert 'Message sent. Thank you for reaching out!' in html
    assert 'Message sent. Thank you for reaching out!' not in client.get('/').text
    assert post(client, '/contact', {**data, 'body':'hi'}, '/').status_code == 422
    invalid = post(client, '/contact', {**data, 'body':'hi'}, '/')
    assert 'id="home"' in invalid.text and 'Enter at least 10 characters.' in invalid.text
    assert client.post('/contact',data=data).status_code == 403


def test_hero_message_button_and_motion_control(client):
    html = client.get('/').text
    assert 'class="button primary hero-message-btn" href="#contact"' in html
    assert 'class="hero-message-icon"' in html
    assert html.index('class="button primary hero-message-btn"') < html.index('01 — INTRODUCTION')
    assert 'Say hello</span>' not in html
    assert 'aria-label="Pause motion effects"' in html


def test_theme_portrait_variants_are_registered_and_preserve_face_except_eyelids(client):
    from PIL import Image, ImageChops, ImageStat
    from io import BytesIO
    light = client.get('/hero-photo')
    dark = client.get('/hero-photo-dark')
    assert light.status_code == dark.status_code == 200
    assert dark.headers['content-type'] == 'image/png'
    a, b = [Image.open(BytesIO(r.content)).convert('RGBA') for r in (light, dark)]
    assert a.size == b.size == (500, 500)
    assert a.getchannel('A').tobytes() == b.getchannel('A').tobytes()
    # Only two small eyelid patches may change in the face; all other pixels stay aligned.
    face_a, face_b = a.crop((0,0,500,310)), b.crop((0,0,500,310))
    for box in ((166,147,228,185), (253,147,315,185)):
        assert ImageChops.difference(a.crop(box).convert('RGB'), b.crop(box).convert('RGB')).getbbox()
        face_b.paste(face_a.crop(box), box[:2])
    assert face_a.tobytes() == face_b.tobytes()
    # Both the actual tie and shirt are unchanged. The jacket is much brighter.
    assert a.crop((231,401,260,495)).tobytes() == b.crop((231,401,260,495)).tobytes()
    assert ImageStat.Stat(b.crop((60,420,140,470)).convert('L')).mean[0] > 175
    assert ImageStat.Stat(a.crop((60,420,140,470)).convert('L')).mean[0] < 90
    html = client.get('/').text
    assert 'class="portrait-dark" aria-hidden="true"' in html
    assert 'src="/hero-photo-dark"' in html
    assert 'hero-photo-dark' not in client.get('/resume').text
    css = client.get('/static/editorial.css').text
    assert 'portrait-variant-unavailable' in css
    assert 'visibility:visible' in css
