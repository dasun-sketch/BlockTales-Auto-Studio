from __future__ import annotations

import json
import threading
from typing import Any

from backend.database import get_connection
from backend.media_engine import render_short
from backend.story_engine import validate_story

_worker: threading.Thread | None = None
_stop = threading.Event()
_wake = threading.Event()


def _connect():
    return get_connection()


def _finish_batch(db, batch_id: int) -> None:
    pending = db.execute(
        "SELECT COUNT(*) n FROM render_jobs WHERE batch_id=? AND status IN ('queued','running')",
        (batch_id,),
    ).fetchone()["n"]
    if pending:
        return
    counts = db.execute(
        "SELECT status,COUNT(*) n FROM render_jobs WHERE batch_id=? GROUP BY status",
        (batch_id,),
    ).fetchall()
    totals = {row["status"]: row["n"] for row in counts}
    final = "completed" if totals.get("completed", 0) and not (totals.get("failed", 0) or totals.get("cancelled", 0)) else (
        "partial" if totals.get("completed", 0) else "failed"
    )
    db.execute("UPDATE batches SET status=? WHERE id=?", (final, batch_id))


def _update_progress(job_id: int, progress: int) -> None:
    db = _connect()
    try:
        db.execute(
            "UPDATE render_jobs SET progress=?,updated_at=CURRENT_TIMESTAMP WHERE id=? AND status='running'",
            (max(0, min(99, int(progress))), job_id),
        )
        db.commit()
    finally:
        db.close()


def _process_job(job: dict[str, Any]) -> None:
    db = _connect()
    try:
        project = db.execute("SELECT * FROM projects WHERE id=?", (job["project_id"],)).fetchone()
        script_row = db.execute("SELECT * FROM project_scripts WHERE project_id=?", (job["project_id"],)).fetchone()
        if project is None or script_row is None:
            raise RuntimeError("Project or saved script no longer exists.")
        script = dict(script_row)
        script["scenes"] = json.loads(script.pop("scenes_json"))
        issues = validate_story(script)
        if issues:
            raise RuntimeError("Script validation failed: " + "; ".join(issues))
        rendered = render_short(
            project["id"], project["title"], script["scenes"], script["narration"],
            script.get("voice_id", ""), script.get("voice_rate", 172), script.get("voice_volume", 0.95),
            progress_callback=lambda value: _update_progress(job["id"], value),
        )
        db.execute(
            "INSERT INTO exports(project_id,file_name,file_path,size_bytes,width,height,fps) VALUES(?,?,?,?,?,?,?)",
            (project["id"], rendered["file_name"], rendered["video_path"], rendered["size_bytes"],
             rendered["width"], rendered["height"], rendered["fps"]),
        )
        db.execute(
            "UPDATE render_jobs SET status='completed',progress=100,error='',updated_at=CURRENT_TIMESTAMP WHERE id=?",
            (job["id"],),
        )
        db.execute(
            "UPDATE batch_items SET status='rendered' WHERE batch_id=? AND project_id=?",
            (job["batch_id"], job["project_id"]),
        )
        db.commit()
    except Exception as exc:
        db.rollback()
        db.execute(
            "UPDATE render_jobs SET status='failed',error=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",
            (str(exc)[:1200], job["id"]),
        )
        db.execute(
            "UPDATE batch_items SET status='failed' WHERE batch_id=? AND project_id=?",
            (job["batch_id"], job["project_id"]),
        )
        db.commit()
    finally:
        db.close()
    db = _connect()
    try:
        _finish_batch(db, job["batch_id"])
        db.commit()
    finally:
        db.close()


def _worker_loop() -> None:
    while not _stop.is_set():
        db = _connect()
        job = None
        try:
            row = db.execute(
                """SELECT j.* FROM render_jobs j
                   JOIN batches b ON b.id=j.batch_id
                   WHERE j.status='queued' AND b.status!='paused'
                   ORDER BY j.created_at,j.id LIMIT 1"""
            ).fetchone()
            if row:
                changed = db.execute(
                    "UPDATE render_jobs SET status='running',attempts=attempts+1,updated_at=CURRENT_TIMESTAMP WHERE id=? AND status='queued'",
                    (row["id"],),
                ).rowcount
                if changed:
                    db.execute("UPDATE batches SET status='running' WHERE id=?", (row["batch_id"],))
                    db.execute(
                        "UPDATE batch_items SET status='rendering' WHERE batch_id=? AND project_id=?",
                        (row["batch_id"], row["project_id"]),
                    )
                    db.commit()
                    job = dict(row)
        finally:
            db.close()
        if job:
            _process_job(job)
            continue
        _wake.wait(1.0)
        _wake.clear()


def start_worker() -> None:
    global _worker
    db = _connect()
    try:
        # A process may have closed while FFmpeg was running. Requeue interrupted work.
        db.execute(
            "UPDATE render_jobs SET status='queued',error='Recovered after an interrupted studio session.',updated_at=CURRENT_TIMESTAMP WHERE status='running'"
        )
        db.execute("UPDATE batches SET status='queued' WHERE status='running'")
        db.commit()
    finally:
        db.close()
    if _worker and _worker.is_alive():
        return
    _stop.clear()
    _worker = threading.Thread(target=_worker_loop, name="blocktales-render-worker", daemon=True)
    _worker.start()
    _wake.set()


def stop_worker() -> None:
    _stop.set()
    _wake.set()
    if _worker and _worker.is_alive():
        _worker.join(timeout=3)


def enqueue_batch_jobs(batch_id: int) -> dict[str, Any]:
    db = _connect()
    try:
        batch = db.execute("SELECT * FROM batches WHERE id=?", (batch_id,)).fetchone()
        if batch is None:
            raise ValueError("Batch not found.")
        existing = db.execute(
            "SELECT COUNT(*) n FROM render_jobs WHERE batch_id=? AND status IN ('queued','running')",
            (batch_id,),
        ).fetchone()["n"]
        if existing:
            raise ValueError("This batch already has jobs waiting or rendering.")
        items = db.execute(
            """SELECT p.id,p.title,p.status,s.scenes_json,s.narration,s.hook
               FROM batch_items i JOIN projects p ON p.id=i.project_id
               LEFT JOIN project_scripts s ON s.project_id=p.id
               WHERE i.batch_id=? ORDER BY i.position""",
            (batch_id,),
        ).fetchall()
        if not items:
            raise ValueError("Add projects to this batch first.")
        added, skipped = [], []
        import json
        for item in items:
            if item["status"] != "approved":
                skipped.append({"project_id": item["id"], "title": item["title"], "reason": "Script has not been approved."})
                continue
            if not item["scenes_json"]:
                skipped.append({"project_id": item["id"], "title": item["title"], "reason": "No saved script."})
                continue
            script = {
                "scenes": json.loads(item["scenes_json"]),
                "narration": item["narration"] or "",
                "hook": item["hook"] or "",
                "point_of_view": "first_person",
            }
            issues = validate_story(script)
            if issues:
                skipped.append({"project_id": item["id"], "title": item["title"], "reason": "; ".join(issues)})
                continue
            previous = db.execute(
                "SELECT status FROM render_jobs WHERE batch_id=? AND project_id=? ORDER BY id DESC LIMIT 1",
                (batch_id, item["id"]),
            ).fetchone()
            if previous and previous["status"] == "completed":
                skipped.append({"project_id": item["id"], "title": item["title"], "reason": "Already rendered in this batch. Use the existing export or create a new batch for another version."})
                continue
            if previous:
                skipped.append({"project_id": item["id"], "title": item["title"], "reason": "A previous job exists. Use Retry in the render queue to rerun a failed job."})
                continue
            cur = db.execute(
                "INSERT INTO render_jobs(batch_id,project_id,status) VALUES(?,?,'queued')",
                (batch_id, item["id"]),
            )
            db.execute(
                "UPDATE batch_items SET status='queued' WHERE batch_id=? AND project_id=?",
                (batch_id, item["id"]),
            )
            added.append({"job_id": cur.lastrowid, "project_id": item["id"], "title": item["title"]})
        if added:
            db.execute("UPDATE batches SET status='queued' WHERE id=?", (batch_id,))
            db.commit()
            _wake.set()
        return {"batch_id": batch_id, "queued": len(added), "jobs": added, "skipped": skipped}
    finally:
        db.close()


def pause_batch_jobs(batch_id: int) -> dict[str, Any]:
    db = _connect()
    try:
        if not db.execute("SELECT 1 FROM batches WHERE id=?", (batch_id,)).fetchone():
            raise ValueError("Batch not found.")
        active = db.execute(
            "SELECT COUNT(*) n FROM render_jobs WHERE batch_id=? AND status IN ('queued','running')",
            (batch_id,),
        ).fetchone()["n"]
        if not active:
            raise ValueError("This batch has no queued or running jobs to pause.")
        db.execute("UPDATE batches SET status='paused' WHERE id=?", (batch_id,))
        db.commit()
        return {"batch_id": batch_id, "status": "paused", "note": "The current render is allowed to finish; remaining jobs are held."}
    finally:
        db.close()


def resume_batch_jobs(batch_id: int) -> dict[str, Any]:
    db = _connect()
    try:
        if not db.execute("SELECT 1 FROM batches WHERE id=?", (batch_id,)).fetchone():
            raise ValueError("Batch not found.")
        waiting = db.execute(
            "SELECT COUNT(*) n FROM render_jobs WHERE batch_id=? AND status='queued'",
            (batch_id,),
        ).fetchone()["n"]
        if not waiting:
            raise ValueError("This batch has no queued jobs to resume.")
        db.execute("UPDATE batches SET status='queued' WHERE id=?", (batch_id,))
        db.commit()
        _wake.set()
        return {"batch_id": batch_id, "status": "queued"}
    finally:
        db.close()


def retry_render_job(job_id: int) -> dict[str, Any]:
    db = _connect()
    try:
        row = db.execute("SELECT * FROM render_jobs WHERE id=?", (job_id,)).fetchone()
        if row is None:
            raise ValueError("Render job not found.")
        if row["status"] != "failed":
            raise ValueError("Only failed render jobs can be retried.")
        db.execute(
            "UPDATE render_jobs SET status='queued',progress=0,error='',updated_at=CURRENT_TIMESTAMP WHERE id=?",
            (job_id,),
        )
        db.execute("UPDATE batches SET status='queued' WHERE id=?", (row["batch_id"],))
        db.execute(
            "UPDATE batch_items SET status='queued' WHERE batch_id=? AND project_id=?",
            (row["batch_id"], row["project_id"]),
        )
        db.commit()
        _wake.set()
        return {"job_id": job_id, "status": "queued"}
    finally:
        db.close()


def queue_snapshot() -> dict[str, Any]:
    db = _connect()
    try:
        rows = db.execute(
            """SELECT j.id,j.batch_id,j.project_id,j.status,j.progress,j.attempts,j.error,
                      j.created_at,j.updated_at,p.title project_title,b.name batch_name,b.status batch_status
               FROM render_jobs j JOIN projects p ON p.id=j.project_id
               JOIN batches b ON b.id=j.batch_id
               ORDER BY j.created_at DESC,j.id DESC LIMIT 100"""
        ).fetchall()
        counts = db.execute("SELECT status,COUNT(*) n FROM render_jobs GROUP BY status").fetchall()
        return {"jobs": [dict(row) for row in rows], "counts": {row["status"]: row["n"] for row in counts},
                "worker": "running" if _worker and _worker.is_alive() else "stopped"}
    finally:
        db.close()
