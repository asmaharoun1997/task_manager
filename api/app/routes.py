from flask import Blueprint, abort, jsonify, render_template, request

from .models import Task, db

bp = Blueprint("api", __name__)


@bp.get("/")
def home():
    """Interface web (page HTML) qui consomme l'API."""
    return render_template("index.html")


@bp.get("/health")
def health():
    """Sonde de santé utilisée par le healthcheck Docker."""
    return {"status": "ok"}, 200


@bp.get("/tasks")
def list_tasks():
    tasks = Task.query.order_by(Task.id).all()
    return jsonify([t.to_dict() for t in tasks])


@bp.post("/tasks")
def create_task():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        abort(400, description="Le champ 'title' est obligatoire.")
    task = Task(title=title, done=bool(data.get("done", False)))
    db.session.add(task)
    db.session.commit()
    return task.to_dict(), 201


@bp.get("/tasks/<int:task_id>")
def get_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        abort(404, description="Tâche introuvable.")
    return task.to_dict()


@bp.put("/tasks/<int:task_id>")
def update_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        abort(404, description="Tâche introuvable.")
    data = request.get_json(silent=True) or {}
    if "title" in data:
        title = (data.get("title") or "").strip()
        if not title:
            abort(400, description="Le champ 'title' ne peut pas être vide.")
        task.title = title
    if "done" in data:
        task.done = bool(data["done"])
    db.session.commit()
    return task.to_dict()


@bp.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        abort(404, description="Tâche introuvable.")
    db.session.delete(task)
    db.session.commit()
    return "", 204
