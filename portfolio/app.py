import os, time, secrets, logging
from pathlib import Path
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import RedirectResponse, PlainTextResponse, Response, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy import select, text, func
from sqlalchemy.exc import SQLAlchemyError
from .database import database, initialize
from .production import resolve_database_url
from .models import Profile, Project, Achievement, Skill, Admin, Message, Portrait, Resume, Training, AwardImage
from .portrait import normalize_photo
from .security import hash_password, verify_password, valid_url, valid_email, csrf_token, csrf_valid

ROOT = Path(__file__).resolve().parent
log = logging.getLogger(__name__)
# Field specs: name, label, widget, maximum length, required.
FIELDS = {
 'resume': [(key,label,'textarea',limit,False) for key,label,limit in [('contact','Contact',1000),('skills','Skills',2000),('languages','Languages',1000),('references','References (public)',1500),('summary','Profile summary',2500),('experience','Work experience',6000),('education','Education',4000)]],
 'profile': [('name','Display name','text',100,True),('headline','Headline','text',160,True),('bio','Hero introduction','textarea',1500,True),('about','About me','textarea',4000,True),('location','Location','text',120,False),('availability','Availability','text',100,False),('github','GitHub profile URL','url',500,False),('linkedin','LinkedIn URL','url',500,False),('email','Public email (optional)','email',254,False)],
 'projects': [('title','Project title','text',120,True),('category','Category','text',80,True),('description','Description','textarea',4000,True),('stack','Technologies (comma separated)','text',500,False),('repo','Repository URL','url',500,False),('live','Live demo URL','url',500,False),('image','Screenshot URL (optional)','url',500,False),('accent','Card accent','accent',20,True),('position','Display order','number',0,False),('published','Publish on portfolio','checkbox',0,False)],
 'achievements': [('title','Achievement title','text',150,True),('issuer','Issuer / organization','text',120,False),('year','Year / date','text',30,False),('description','Description','textarea',3000,False),('link','Certificate or reference URL','url',500,False),('position','Display order','number',0,False),('published','Publish on portfolio','checkbox',0,False)],
 'skills': [('name','Skill name','text',80,True),('category','Category','text',80,True),('position','Display order','number',0,False)],
}
FIELDS['trainings'] = FIELDS['achievements'] + [('image','Event photo URL (optional)','url',500,False)]
FIELDS['achievements'] = FIELDS['achievements'] + [('image','Award photo URL (optional; HTTPS recommended)','url',500,False)]
MODELS = {'projects':Project,'achievements':Achievement,'skills':Skill,'trainings':Training}

def validate(form, fields):
    values, errors = {}, {}
    for key,label,kind,limit,required in fields:
        raw = form.get(key,'')
        v = raw.strip() if isinstance(raw,str) else ''
        if kind == 'checkbox': values[key] = v == 'on'; continue
        if kind == 'number':
            try:
                values[key] = int(v or '0')
                if not 0 <= values[key] <= 9999: raise ValueError()
            except ValueError: errors[key] = 'Enter a whole number from 0 to 9999.'; values[key] = v
            continue
        values[key] = v
        if required and not v: errors[key] = f'{label} is required.'
        elif len(v)>limit: errors[key] = f'Use at most {limit} characters.'
        elif kind=='url' and not valid_url(v): errors[key] = 'Enter a valid http:// or https:// URL.'
        elif kind=='email' and v and not valid_email(v): errors[key] = 'Enter a valid email address.'
        elif kind=='accent' and v not in ('green','blue','purple','orange'): errors[key] = 'Choose a supported accent.'
    return values, errors

class RateLimit:
    def __init__(self): self.hits = defaultdict(deque)
    def allow(self, key, limit, window):
        now=time.monotonic()
        if len(self.hits) >= 4096:
            for k in list(self.hits):
                if not self.hits[k] or now-self.hits[k][-1]>900: del self.hits[k]
            if len(self.hits)>=4096 and key not in self.hits: return False
        q=self.hits[key]
        while q and now-q[0]>=window: q.popleft()
        if len(q)>=limit: return False
        q.append(now); return True


def create_app(database_url=None, secret=None, demo=None, secure=None):
    load_dotenv()
    url=database_url or resolve_database_url()
    secret=secret or os.getenv('SECRET_KEY','')
    if not url: raise RuntimeError('DATABASE_URL missing. Copy .env.example to .env and configure it, or use the preview command.')
    if len(secret)<32: raise RuntimeError('SECRET_KEY must contain at least 32 characters.')
    demo = os.getenv('DEMO_CONTENT','0')=='1' if demo is None else demo
    secure = os.getenv('COOKIE_SECURE','0')=='1' if secure is None else secure
    engine, sessions = database(url)
    templates=Jinja2Templates(directory=str(ROOT/'templates'))
    templates.env.globals['csrf_token']=csrf_token
    limiter=RateLimit()
    dummy_hash=hash_password(secrets.token_hex(24))
    @asynccontextmanager
    async def lifespan(app):
        initialize(engine,sessions,demo)
        yield
        engine.dispose()
    app=FastAPI(title='Folio / Python', lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    app.state.sessions=sessions
    app.add_middleware(SessionMiddleware, secret_key=secret, session_cookie='folio_session', max_age=1800, same_site='lax', https_only=secure)
    app.mount('/static',StaticFiles(directory=str(ROOT/'static')),name='static')
    def render(request, template, status=200, **context):
        return templates.TemplateResponse(request=request,name=template,context=context,status_code=status)
    def redirect(path): return RedirectResponse(path,status_code=303)
    def flash(request,msg): request.session['flash']=msg
    def admin_user(request,db):
        if not request.session.get('admin'): return None
        if time.time()-request.session.get('last',0)>1800:
            request.session.clear(); return None
        user=db.get(Admin,request.session['admin'])
        if not user or user.revision!=request.session.get('revision'):
            request.session.clear(); return None
        request.session['last']=time.time(); return user
    def require_csrf(request,form):
        if not csrf_valid(request,form): raise HTTPException(403,'Invalid or expired form. Refresh and try again.')
    async def get_form(request):
        if request.headers.get('content-type','').split(';')[0] != 'application/x-www-form-urlencoded':
            raise HTTPException(415,'Unsupported form type.')
        data=bytearray()
        async for chunk in request.stream():
            if len(data)+len(chunk)>64000: raise HTTPException(413,'Form is too large.')
            data.extend(chunk)
        from urllib.parse import parse_qsl
        try: return dict(parse_qsl(data.decode('utf-8'),keep_blank_values=True,max_num_fields=40))
        except (ValueError, UnicodeError): raise HTTPException(400,'Invalid form.')
    def public_context(db):
        portrait=db.get(Portrait,1)
        return dict(award_images={row.achievement_id: row.url for row in db.scalars(select(AwardImage)).all()},trainings=db.scalars(select(Training).where(Training.published.is_(True)).order_by(Training.position,Training.id)).all(),resume=db.get(Resume,1),has_photo=portrait is not None,profile=db.get(Profile,1),projects=db.scalars(select(Project).where(Project.published.is_(True)).order_by(Project.position,Project.id)).all(),achievements=db.scalars(select(Achievement).where(Achievement.published.is_(True)).order_by(Achievement.position,Achievement.id)).all(),skills=db.scalars(select(Skill).order_by(Skill.position,Skill.id)).all())
    @app.middleware('http')
    async def headers(request,call_next):
        response=await call_next(request)
        response.headers['X-Content-Type-Options']='nosniff'
        response.headers['X-Frame-Options']='DENY'
        response.headers['Referrer-Policy']='strict-origin-when-cross-origin'
        response.headers['Permissions-Policy']='camera=(), microphone=(), geolocation=()'
        response.headers['Content-Security-Policy']="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' https: http: data:; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        if secure: response.headers['Strict-Transport-Security']='max-age=31536000'
        if not request.url.path.startswith('/static/'): response.headers['Cache-Control']='no-store'
        return response
    @app.exception_handler(HTTPException)
    async def error(request,exc): return render(request,'error.html',exc.status_code,code=exc.status_code,message=exc.detail)
    from starlette.exceptions import HTTPException as StarletteHTTPException
    app.add_exception_handler(StarletteHTTPException,error)
    @app.exception_handler(SQLAlchemyError)
    async def db_error(request,exc):
        log.error('Database operation failed: %s', type(exc).__name__)
        return render(request,'error.html',503,code=503,message='Database temporarily unavailable. Please try again.')
    @app.exception_handler(Exception)
    async def unexpected(request,exc):
        log.error('Unexpected error: %s', type(exc).__name__)
        return render(request,'error.html',500,code=500,message='Something went wrong. Please try again.')
    @app.get('/health')
    def health():
        try:
            with sessions() as db: db.execute(text('SELECT 1'))
            return {'status':'ok','database':'connected'}
        except SQLAlchemyError: return PlainTextResponse('Database unavailable',503)
    @app.get('/manifest.webmanifest')
    def manifest():
        return FileResponse(ROOT/'static'/'manifest.webmanifest', media_type='application/manifest+json')
    @app.get('/sw.js')
    def service_worker():
        return FileResponse(ROOT/'static'/'sw.js', media_type='application/javascript')
    @app.get('/profile-photo')
    def profile_photo():
        with sessions() as db:
            item=db.get(Portrait,1)
            if not item: raise HTTPException(404,'No profile photo uploaded.')
            return Response(item.image,media_type='image/jpeg')
    @app.get('/hero-photo')
    def hero_photo():
        # Homepage image is independent of the formal database portrait.
        return FileResponse(ROOT/'assets'/'owner-home.png',media_type='image/png')

    @app.get('/hero-photo-dark')
    def hero_photo_dark():
        # Same pose and alpha mask; dark mode has a white jacket and closed eyes.
        return FileResponse(ROOT/'assets'/'owner-home-dark.png',media_type='image/png')
    @app.get('/')
    @app.get('/projects')
    @app.get('/about')
    @app.get('/skills')
    @app.get('/trainings')
    @app.get('/achievements')
    @app.get('/resume')
    @app.get('/contact')
    def home(request:Request):
        page={'/':'home','/projects':'work','/about':'about','/skills':'skills','/trainings':'trainings','/achievements':'achievements','/resume':'resume','/contact':'contact'}[request.url.path]
        with sessions() as db:
            return render(request,'home.html',page=page,**public_context(db),notice=request.session.pop('flash',None) if page in ('home','contact') else None,errors={},form={})
    @app.post('/contact')
    async def contact(request:Request):
        form=await get_form(request); require_csrf(request,form)
        ip=request.client.host if request.client else 'unknown'
        if not limiter.allow(('contact',ip),5,600): raise HTTPException(429,'Too many messages. Try again later.')
        values,errors=validate(form,[('name','Name','text',100,True),('email','Email','email',254,True),('body','Message','textarea',3000,True)])
        return_home = form.get('return_to') == 'home'
        destination = '/#contact' if return_home else '/contact'
        if form.get('website'): return redirect(destination)
        if len(values['body'])<10: errors['body']='Enter at least 10 characters.'
        with sessions.begin() as db:
            if errors: return render(request,'home.html',422,page='home' if return_home else 'contact',**public_context(db),notice=None,errors=errors,form=values)
            db.add(Message(**values))
        flash(request,'Message sent. Thank you for reaching out!'); return redirect(destination)
    @app.get('/admin/login')
    def login_page(request:Request):
        with sessions() as db:
            if admin_user(request,db): return redirect('/admin')
        return render(request,'login.html',error=None)
    @app.post('/admin/login')
    async def login(request:Request):
        form=await get_form(request); require_csrf(request,form)
        ip=request.client.host if request.client else 'unknown'
        if not limiter.allow(('login',ip),8,300): raise HTTPException(429,'Too many attempts. Try again in a few minutes.')
        username=form.get('username','').strip().lower(); password=form.get('password','')
        with sessions() as db:
            user=db.scalar(select(Admin).where(Admin.username==username)) if len(username)<=80 else None
            valid=verify_password(password,user.password_hash if user else dummy_hash)
            if not user or not valid: return render(request,'login.html',401,error='Invalid username or password.')
            request.session.clear(); request.session.update(admin=user.id,revision=user.revision,last=time.time())
        return redirect('/admin')
    @app.post('/admin/logout')
    async def logout(request:Request):
        form=await get_form(request); require_csrf(request,form)
        with sessions.begin() as db:
            user=admin_user(request,db)
            if user: user.revision+=1
        request.session.clear(); return redirect('/')
    @app.get('/admin')
    def dashboard(request:Request):
        with sessions() as db:
            if not admin_user(request,db): return redirect('/admin/login')
            counts={key:db.scalar(select(func.count()).select_from(model)) for key,model in MODELS.items()}
            counts['messages']=db.scalar(select(func.count()).select_from(Message).where(Message.read.is_(False)))
            return render(request,'dashboard.html',counts=counts,profile=db.get(Profile,1),notice=request.session.pop('flash',None))
    @app.get('/admin/profile')
    def profile_edit(request:Request):
        with sessions() as db:
            if not admin_user(request,db): return redirect('/admin/login')
            return render(request,'editor.html',section='profile',fields=FIELDS['profile'],values=db.get(Profile,1),errors={},heading='Edit profile',action='/admin/profile')
    @app.post('/admin/profile')
    async def profile_save(request:Request):
        form=await get_form(request)
        with sessions.begin() as db:
            if not admin_user(request,db): return redirect('/admin/login')
            require_csrf(request,form); values,errors=validate(form,FIELDS['profile'])
            if errors: return render(request,'editor.html',422,section='profile',fields=FIELDS['profile'],values=values,errors=errors,heading='Edit profile',action='/admin/profile')
            profile=db.get(Profile,1)
            for k,v in values.items(): setattr(profile,k,v)
        flash(request,'Profile updated.'); return redirect('/admin')
    @app.get('/admin/resume')
    def resume_edit(request:Request):
        with sessions() as db:
            if not admin_user(request,db): return redirect('/admin/login')
            return render(request,'editor.html',section='resume',fields=FIELDS['resume'],values=db.get(Resume,1),errors={},heading='Edit résumé (public)',action='/admin/resume',notice=request.session.pop('flash',None))
    @app.post('/admin/resume')
    async def resume_save(request:Request):
        form=await get_form(request)
        with sessions.begin() as db:
            if not admin_user(request,db): return redirect('/admin/login')
            require_csrf(request,form); values,errors=validate(form,FIELDS['resume'])
            if errors: return render(request,'editor.html',422,section='resume',fields=FIELDS['resume'],values=values,errors=errors,heading='Edit résumé (public)',action='/admin/resume')
            item=db.get(Resume,1)
            for k,v in values.items(): setattr(item,k,v)
        flash(request,'Résumé updated.'); return redirect('/admin/resume')
    @app.get('/admin/photo')
    def photo_editor(request:Request):
        with sessions() as db:
            if not admin_user(request,db): return redirect('/admin/login')
            return render(request,'photo.html',profile=db.get(Profile,1),has_photo=db.get(Portrait,1) is not None,notice=request.session.pop('flash',None))
    @app.post('/admin/photo')
    async def photo_upload(request:Request):
        with sessions() as db:
            if not admin_user(request,db): raise HTTPException(401,'Sign in again.')
            require_csrf(request,{'csrf':request.headers.get('x-csrf-token','')})
        if request.headers.get('content-type','').split(';')[0] not in ('image/jpeg','image/png','image/webp'):
            raise HTTPException(415,'Choose a JPG, PNG or WebP image.')
        data=bytearray()
        async for chunk in request.stream():
            if len(data)+len(chunk)>8*1024*1024: raise HTTPException(413,'Maximum photo size is 8 MB.')
            data.extend(chunk)
        from starlette.concurrency import run_in_threadpool
        try: image=await run_in_threadpool(normalize_photo,bytes(data))
        except ValueError as exc: raise HTTPException(422,str(exc))
        with sessions.begin() as db:
            if not admin_user(request,db): raise HTTPException(401,'Sign in again.')
            db.merge(Portrait(id=1,image=image))
        flash(request,'Profile photo updated.'); return JSONResponse({'status':'ok'})
    @app.post('/admin/photo/remove')
    async def photo_remove(request:Request):
        form=await get_form(request)
        with sessions.begin() as db:
            if not admin_user(request,db): return redirect('/admin/login')
            require_csrf(request,form); item=db.get(Portrait,1)
            if item: db.delete(item)
        flash(request,'Profile photo removed.'); return redirect('/admin/photo')
    @app.get('/admin/messages')
    def inbox(request:Request):
        with sessions() as db:
            if not admin_user(request,db): return redirect('/admin/login')
            rows=db.scalars(select(Message).order_by(Message.created.desc(),Message.id.desc()).limit(500)).all()
            return render(request,'inbox.html',rows=rows,notice=request.session.pop('flash',None))
    @app.post('/admin/messages/{item_id}/{action}')
    async def message_action(request:Request,item_id:int,action:str):
        form=await get_form(request)
        with sessions.begin() as db:
            if not admin_user(request,db): return redirect('/admin/login')
            require_csrf(request,form); item=db.get(Message,item_id)
            if not item or action not in ('read','delete'): raise HTTPException(404,'Message not found.')
            if action=='delete': db.delete(item)
            else: item.read=True
        flash(request,'Message updated.'); return redirect('/admin/messages')
    @app.get('/admin/{section}')
    def listing(request:Request,section:str):
        with sessions() as db:
            if not admin_user(request,db): return redirect('/admin/login')
            if section not in MODELS: raise HTTPException(404,'Section not found.')
            model=MODELS[section]; rows=db.scalars(select(model).order_by(model.position,model.id)).all()
            return render(request,'listing.html',section=section,rows=rows,notice=request.session.pop('flash',None))
    @app.get('/admin/{section}/new')
    @app.get('/admin/{section}/{item_id}/edit')
    def editor(request:Request,section:str,item_id:int=0):
        with sessions() as db:
            if not admin_user(request,db): return redirect('/admin/login')
            if section not in MODELS: raise HTTPException(404,'Section not found.')
            item=db.get(MODELS[section],item_id) if item_id else None
            if item_id and not item: raise HTTPException(404,'Item not found.')
            defaults={'accent':'green','category':'Web application' if section=='projects' else 'Development','position':0}
            action=f'/admin/{section}/{item_id}/edit' if item_id else f'/admin/{section}/new'
            editor_values=item or defaults
            if section=='achievements' and item:
                editor_values={field[0]:getattr(item,field[0],'') for field in FIELDS[section]}
                photo=db.get(AwardImage,item.id)
                editor_values['image']=photo.url if photo else ''
            return render(request,'editor.html',section=section,fields=FIELDS[section],values=editor_values,errors={},heading=('Edit ' if item_id else 'New ')+section.rstrip('s'),action=action)
    @app.post('/admin/{section}/new')
    @app.post('/admin/{section}/{item_id}/edit')
    async def save(request:Request,section:str,item_id:int=0):
        form=await get_form(request)
        with sessions.begin() as db:
            if not admin_user(request,db): return redirect('/admin/login')
            require_csrf(request,form)
            if section not in MODELS: raise HTTPException(404,'Section not found.')
            model=MODELS[section]; item=db.get(model,item_id) if item_id else None
            if item_id and not item: raise HTTPException(404,'Item not found.')
            values,errors=validate(form,FIELDS[section])
            if errors: return render(request,'editor.html',422,section=section,fields=FIELDS[section],values=values,errors=errors,heading=('Edit ' if item_id else 'New ')+section.rstrip('s'),action=request.url.path)
            image=values.pop('image','') if section=='achievements' else None
            if item:
                for k,v in values.items(): setattr(item,k,v)
            else:
                item=model(**values); db.add(item); db.flush()
            if section=='achievements':
                photo=db.get(AwardImage,item.id)
                if image: db.merge(AwardImage(achievement_id=item.id,url=image))
                elif photo: db.delete(photo)
        flash(request,'Changes saved.'); return redirect(f'/admin/{section}')
    @app.post('/admin/{section}/{item_id}/delete')
    async def delete(request:Request,section:str,item_id:int):
        form=await get_form(request)
        with sessions.begin() as db:
            if not admin_user(request,db): return redirect('/admin/login')
            require_csrf(request,form)
            if section not in MODELS: raise HTTPException(404,'Section not found.')
            item=db.get(MODELS[section],item_id)
            if not item: raise HTTPException(404,'Item not found.')
            if section=='achievements':
                photo=db.get(AwardImage,item.id)
                if photo: db.delete(photo)
            db.delete(item)
        flash(request,'Item deleted.'); return redirect(f'/admin/{section}')
    return app
