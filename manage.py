import argparse, getpass, os, secrets, sys, re
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from portfolio.database import database, initialize
from portfolio.models import Admin
from portfolio.security import hash_password
from portfolio.production import resolve_database_url

ROOT=Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser(description='Portfolio management commands')
    sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('init-db')
    a=sub.add_parser('create-admin'); a.add_argument('--username',default='admin')
    a=sub.add_parser('reset-password'); a.add_argument('--username',default='admin')
    a=sub.add_parser('run'); a.add_argument('--host',default='127.0.0.1'); a.add_argument('--port',type=int,default=None)
    a=sub.add_parser('preview'); a.add_argument('--port',type=int,default=8000); a.add_argument('--username',default='admin')
    sub.add_parser('generate-secret')
    args=parser.parse_args(); load_dotenv(ROOT/'.env')
    if args.command=='generate-secret': print(secrets.token_urlsafe(48)); return
    if args.command=='preview':
        folder=ROOT/'instance'; folder.mkdir(exist_ok=True)
        keyfile=folder/'preview.key'
        if not keyfile.exists(): keyfile.write_text(secrets.token_urlsafe(48),encoding='utf-8')
        os.environ.update(DATABASE_URL='sqlite:///'+(folder/'preview.db').as_posix(),SECRET_KEY=keyfile.read_text().strip(),DEMO_CONTENT='1',COOKIE_SECURE='0')
    try: url=resolve_database_url()
    except ValueError: parser.error('Invalid DB_* configuration. Check all five database variables and port.')
    if not url: parser.error('Configure DATABASE_URL in .env first, or use python manage.py preview.')
    try:
        if args.command=='run':
            import uvicorn
            from portfolio.app import create_app
            uvicorn.run(create_app(),host=args.host,port=args.port if args.port is not None else int(os.getenv('PORT','8000'))); return
        engine,sessions=database(url); initialize(engine,sessions,os.getenv('DEMO_CONTENT','0')=='1')
        if args.command=='init-db': print('Database initialized.'); return
        username=args.username.strip().lower()
        if not re.fullmatch(r'[a-z0-9_.-]{3,80}',username): parser.error('Username must contain 3–80 letters, numbers, dots, hyphens or underscores.')
        with sessions() as db: existing=db.scalar(select(Admin).where(Admin.username==username))
        if args.command=='preview' and existing:
            print(f'Preview account exists: {username}. Use the password you created earlier.')
        elif args.command=='create-admin' and existing: parser.error('Admin already exists. Use reset-password.')
        elif args.command=='reset-password' and not existing: parser.error('Admin not found.')
        else:
            print(f'Set password for {username} (12–128 characters). Input is hidden.')
            pw=getpass.getpass('Password: '); confirm=getpass.getpass('Confirm: ')
            if pw!=confirm or not 12<=len(pw)<=128 or len(pw.encode())>256: parser.error('Passwords must match and be 12–128 characters, at most 256 UTF-8 bytes.')
            with sessions.begin() as db:
                user=db.scalar(select(Admin).where(Admin.username==username))
                if user: user.password_hash=hash_password(pw); user.revision+=1
                else: db.add(Admin(username=username,password_hash=hash_password(pw)))
            print('Admin account saved.')
        engine.dispose()
        if args.command=='preview':
            import uvicorn
            from portfolio.app import create_app
            print('Preview uses SQLite only; it does not modify your MySQL database.')
            uvicorn.run(create_app(),host='127.0.0.1',port=args.port)
    except (SQLAlchemyError,ImportError,ValueError,RuntimeError) as exc:
        print(f'Setup failed ({type(exc).__name__}). Check DATABASE_URL, database server, credentials, dependencies and SECRET_KEY. For port errors, try another port.',file=sys.stderr); sys.exit(1)

if __name__=='__main__': main()
