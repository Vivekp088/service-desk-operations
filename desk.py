"""Single-operator service desk. All changes and events commit together."""

import sqlite3, secrets, os, time
from contextlib import closing
from flask import Flask, request, session, render_template, redirect, flash, abort


def connect(path):
    db = sqlite3.connect(path, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.executescript("""
 PRAGMA foreign_keys=ON;
 CREATE TABLE IF NOT EXISTS people(id TEXT PRIMARY KEY, role TEXT, active INT DEFAULT 1);
 CREATE TABLE IF NOT EXISTS assets(id TEXT PRIMARY KEY, owner TEXT REFERENCES people(id));
 CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY, person TEXT REFERENCES people(id), issue TEXT, due INT, closed INT, resolution TEXT);
 CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, at INT, action TEXT, subject TEXT, detail TEXT);
 """)
    return db


def apply(db, action, key, detail="", now=None):
    now = int(time.time()) if now is None else now
    key = key.strip()
    detail = detail.strip()
    if not 1 <= len(key) <= 48 or len(detail) > 180:
        raise ValueError("Use a valid identifier and at most 180 characters of detail.")
    with db:
        db.execute("BEGIN IMMEDIATE")

        def active(person):
            if not db.execute(
                "SELECT 1 FROM people WHERE id=? AND active=1", (person,)
            ).fetchone():
                raise ValueError("Select an active person.")

        def change(sql, *args):
            if db.execute(sql, args).rowcount != 1:
                raise ValueError(
                    "No eligible record. Check ownership or current status."
                )

        if action == "join" and detail in ("support", "analyst", "operations"):
            change("INSERT INTO people(id,role) VALUES(?,?)", key, detail)
        elif action == "move" and detail in ("support", "analyst", "operations"):
            active(key)
            change("UPDATE people SET role=? WHERE id=?", detail, key)
        elif action == "leave":
            active(key)
            if db.execute(
                "SELECT 1 FROM tickets WHERE person=? AND closed IS NULL", (key,)
            ).fetchone():
                raise ValueError("Resolve outstanding tickets first.")
            released = db.execute(
                "UPDATE assets SET owner=NULL WHERE owner=?", (key,)
            ).rowcount
            change("UPDATE people SET active=0,role=NULL WHERE id=?", key)
            detail = f"{released} assets released"
        elif action == "register":
            change("INSERT INTO assets(id) VALUES(?)", key)
        elif action == "assign":
            active(detail)
            change(
                "UPDATE assets SET owner=? WHERE id=? AND owner IS NULL", detail, key
            )
        elif action == "return":
            change("UPDATE assets SET owner=NULL WHERE id=? AND owner IS NOT NULL", key)
        elif action in ("normal", "urgent") and detail:
            active(key)
            due = now + (3600 if action == "urgent" else 28800)
            ticket = db.execute(
                "INSERT INTO tickets(person,issue,due) VALUES(?,?,?)",
                (key, detail, due),
            ).lastrowid
            detail = f"#{ticket} {detail}"
        elif action == "resolve" and detail:
            change(
                "UPDATE tickets SET closed=?,resolution=? WHERE id=? AND closed IS NULL",
                now,
                detail,
                key,
            )
        else:
            raise ValueError("Check action, role and required details.")
        db.execute(
            "INSERT INTO events(at,action,subject,detail) VALUES(?,?,?,?)",
            (now, action, key, detail),
        )


def queue(db, now):
    return db.execute(
        """SELECT *, CASE WHEN closed IS NULL THEN CASE WHEN due<? THEN 'Overdue' ELSE 'Open' END
 WHEN closed<=due THEN 'Met' ELSE 'Late' END AS sla FROM tickets ORDER BY closed IS NOT NULL,due,id""",
        (now,),
    ).fetchall()


def make(path="desk.db"):
    app = Flask(__name__)
    app.secret_key = secrets.token_bytes(32)
    app.config.update(
        TRUSTED_HOSTS=["localhost", "127.0.0.1"],
        SESSION_COOKIE_SAMESITE="Strict",
        MAX_CONTENT_LENGTH=8192,
    )

    @app.route("/", methods=["GET", "POST"])
    def home():
        with closing(connect(path)) as db:
            if request.method == "POST":
                if (
                    not session.get("token")
                    or request.form.get("token") != session["token"]
                ):
                    abort(403)
                try:
                    apply(
                        db,
                        request.form["action"],
                        request.form["key"],
                        request.form.get("detail", ""),
                    )
                except sqlite3.IntegrityError:
                    flash("That ID is already registered.")
                except ValueError as err:
                    flash(str(err))
                else:
                    flash("Change recorded.")
                return redirect("/")
            session.setdefault("token", secrets.token_hex())
            tickets = queue(db, int(time.time()))
            return render_template(
                "desk.html",
                tickets=tickets,
                people=db.execute("SELECT * FROM people"),
                assets=db.execute("SELECT * FROM assets"),
                events=db.execute("SELECT * FROM events ORDER BY id DESC LIMIT 30"),
                counts=db.execute(
                    "SELECT action,count(*) AS total FROM events GROUP BY action ORDER BY total DESC"
                ),
                overdue=sum(t["sla"] == "Overdue" for t in tickets),
            )

    return app


if __name__ == "__main__":
    make().run(host="127.0.0.1", port=5051)
