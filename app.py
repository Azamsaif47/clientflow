import os
import secrets
from flask import abort, flash, g, jsonify, redirect, render_template, request
from core import database, query, stamp, field, day, choice, private, owned, make_app

SCHEMA='''
CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),name TEXT NOT NULL,client TEXT NOT NULL,description TEXT NOT NULL,due_date TEXT NOT NULL,stage TEXT NOT NULL DEFAULT 'active' CHECK(stage IN ('active','paused','completed')),portal_key TEXT UNIQUE NOT NULL,created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS deliverables(id INTEGER PRIMARY KEY,project_id INTEGER NOT NULL REFERENCES projects(id),title TEXT NOT NULL,description TEXT NOT NULL,due_date TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'planned' CHECK(status IN ('planned','in_progress','review','approved','changes')));
CREATE TABLE IF NOT EXISTS comments(id INTEGER PRIMARY KEY,project_id INTEGER NOT NULL REFERENCES projects(id),author TEXT NOT NULL,body TEXT NOT NULL,created_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS projects_owner ON projects(user_id);
CREATE INDEX IF NOT EXISTS deliverables_project ON deliverables(project_id);
CREATE INDEX IF NOT EXISTS comments_project ON comments(project_id);
'''
STAGES=('active','paused','completed')
STATUSES=('planned','in_progress','review','approved','changes')


def create_app(config=None):
    app=make_app('ClientFlow',SCHEMA,config)

    @app.get('/')
    @private
    def index():
        search=request.args.get('q','').strip()[:200]
        stage=request.args.get('stage','active')
        if stage not in (*STAGES,'all'): stage='active'
        all_projects=query('SELECT p.*,COUNT(d.id) total,COALESCE(SUM(d.status="approved"),0) approved,COALESCE(SUM(d.status="review"),0) review FROM projects p LEFT JOIN deliverables d ON d.project_id=p.id WHERE p.user_id=? GROUP BY p.id ORDER BY p.due_date="",p.due_date,p.id DESC',(g.user['id'],))
        projects=[p for p in all_projects if (stage=='all' or p['stage']==stage) and search.lower() in (p['name']+' '+p['client']).lower()]
        reviews=query('SELECT d.*,p.name project_name FROM deliverables d JOIN projects p ON p.id=d.project_id WHERE p.user_id=? AND d.status="review" ORDER BY d.due_date',(g.user['id'],))
        return render_template('index.html',title='Projects',projects=projects,all_projects=all_projects,reviews=reviews,search=search,stage=stage)

    @app.route('/new',methods=['GET','POST'])
    @private
    def new_project():
        if request.method=='POST':
            with database():
                project_id=database().execute('INSERT INTO projects(user_id,name,client,description,due_date,portal_key,created_at) VALUES (?,?,?,?,?,?,?)',(g.user['id'],field('name',150),field('client',150),field('description',5000,True),day('due_date'),secrets.token_urlsafe(32),stamp())).lastrowid
            flash('Project created. Add your first deliverable.')
            return redirect(f'/projects/{project_id}')
        return render_template('new.html',title='New project')

    def project_view(project,public=False):
        deliverables=query('SELECT * FROM deliverables WHERE project_id=? ORDER BY due_date="",due_date,id',(project['id'],))
        comments=query('SELECT * FROM comments WHERE project_id=? ORDER BY id DESC',(project['id'],))
        return render_template('detail.html',title=project['name'],project=project,deliverables=deliverables,comments=comments,public=public,statuses=STATUSES,stages=STAGES)

    @app.get('/projects/<int:project_id>')
    @private
    def detail(project_id):
        return project_view(owned('projects',project_id))

    @app.post('/projects/<int:project_id>/stage')
    @private
    def update_stage(project_id):
        owned('projects',project_id)
        with database(): database().execute('UPDATE projects SET stage=? WHERE id=?',(choice('stage',STAGES),project_id))
        flash('Project status updated.');return redirect(f'/projects/{project_id}')

    @app.post('/projects/<int:project_id>/deliverables')
    @private
    def add_deliverable(project_id):
        owned('projects',project_id)
        with database():database().execute('INSERT INTO deliverables(project_id,title,description,due_date) VALUES (?,?,?,?)',(project_id,field('title',150),field('description',5000,True),day('due_date')))
        flash('Deliverable added.');return redirect(f'/projects/{project_id}')

    @app.post('/deliverables/<int:deliverable_id>/status')
    @private
    def update_deliverable(deliverable_id):
        deliverable=query('SELECT * FROM deliverables WHERE id=?',(deliverable_id,),True)
        if not deliverable:abort(404)
        owned('projects',deliverable['project_id'])
        status=choice('status',('planned','in_progress','review'))
        with database():database().execute('UPDATE deliverables SET status=? WHERE id=?',(status,deliverable_id))
        flash('Deliverable updated. Client decisions are recorded through the client portal.')
        return redirect(f'/projects/{deliverable["project_id"]}')

    @app.post('/projects/<int:project_id>/rotate-link')
    @private
    def rotate_link(project_id):
        owned('projects',project_id)
        with database():database().execute('UPDATE projects SET portal_key=? WHERE id=?',(secrets.token_urlsafe(32),project_id))
        flash('New portal link created. The previous link no longer works.');return redirect(f'/projects/{project_id}')

    @app.post('/projects/<int:project_id>/comments')
    @private
    def add_comment(project_id):
        owned('projects',project_id)
        with database():database().execute('INSERT INTO comments(project_id,author,body,created_at) VALUES (?,?,?,?)',(project_id,g.user['name'],field('body',5000),stamp()))
        flash('Update shared with your client.');return redirect(f'/projects/{project_id}')

    def public_project(key):
        project=query('SELECT * FROM projects WHERE portal_key=?',(key,),True)
        if not project:abort(404,'This project link is invalid or has been replaced.')
        return project

    @app.get('/client/<key>')
    def portal(key):return project_view(public_project(key),True)

    @app.post('/client/<key>/decision/<int:deliverable_id>')
    def decision(key,deliverable_id):
        project=public_project(key)
        deliverable=query('SELECT * FROM deliverables WHERE id=? AND project_id=?',(deliverable_id,project['id']),True)
        if not deliverable:abort(404)
        if deliverable['status']!='review':abort(409,'This deliverable is not currently awaiting review.')
        decision=choice('decision',('approved','changes'))
        feedback=field('feedback',5000,decision=='approved')
        with database():
            updated=database().execute('UPDATE deliverables SET status=? WHERE id=? AND status="review"',(decision,deliverable_id))
            if updated.rowcount!=1:abort(409,'A decision has already been recorded.')
            database().execute('INSERT INTO comments(project_id,author,body,created_at) VALUES (?,?,?,?)',(project['id'],project['client'],f'{deliverable["title"]}: {"Approved" if decision=="approved" else "Changes requested"}. '+feedback,stamp()))
        flash('Your feedback has been saved.');return redirect(f'/client/{key}')

    @app.get('/export')
    @private
    def export():
        projects=query('SELECT id,name,client,description,due_date,stage,created_at FROM projects WHERE user_id=?',(g.user['id'],))
        for project in projects:
            project['deliverables']=query('SELECT title,description,due_date,status FROM deliverables WHERE project_id=?',(project['id'],))
            project['updates']=query('SELECT author,body,created_at FROM comments WHERE project_id=?',(project['id'],))
        response=jsonify(projects=projects);response.headers['Content-Disposition']='attachment; filename="clientflow-export.json"';return response

    return app


app=create_app()
if __name__=='__main__':app.run(host='127.0.0.1',port=int(os.environ.get('PORT',5058)))
