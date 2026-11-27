import secrets
from datetime import date,timedelta
from werkzeug.security import generate_password_hash
from app import app
from core import database,query,stamp

with app.app_context():
    if query("SELECT id FROM users WHERE email='demo@local.invalid'",one=True):
        print('Demo already exists; unchanged.')
    else:
        with database():
            user=database().execute('INSERT INTO users(name,email,password) VALUES (?,?,?)',('Maya · Demo','demo@local.invalid',generate_password_hash(secrets.token_urlsafe(32)))).lastrowid
            samples=[('Brand & website refresh','Fieldwork Studio',12,['Discovery & direction','Visual identity','Homepage designs','Website build'],['approved','review','in_progress','planned']),('Customer onboarding','Lumen Design',5,['Journey mapping','Email sequence','Welcome experience'],['approved','approved','review']),('Product launch campaign','Orbit Labs',24,['Launch brief','Campaign concepts','Launch assets'],['approved','in_progress','planned']),('Quarterly report design','Common Ground',-2,['Data layout','Report design'],['approved','review'])]
            for name,client,days,titles,statuses in samples:
                project=database().execute('INSERT INTO projects(user_id,name,client,description,due_date,portal_key,created_at) VALUES (?,?,?,?,?,?,?)',(user,name,client,'A focused engagement with clear deliverables, a shared review process, and one place for client feedback.',(date.today()+timedelta(days=days)).isoformat(),secrets.token_urlsafe(32),stamp())).lastrowid
                for i,(title,status) in enumerate(zip(titles,statuses)):
                    database().execute('INSERT INTO deliverables(project_id,title,description,due_date,status) VALUES (?,?,?,?,?)',(project,title,'Review the scope and direction for this milestone. Feedback is captured in the client portal.',(date.today()+timedelta(days=days-len(titles)+i)).isoformat(),status))
                database().execute('INSERT INTO comments(project_id,author,body,created_at) VALUES (?,?,?,?)',(project,'Maya','The project plan is ready. We’ll keep milestones and decisions updated here.',stamp()))
        print('Created 4 fictional demo projects. Enable DEMO_MODE=1 and visit /demo locally.')
