import csv
import io
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, Response, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import CheckConstraint, UniqueConstraint
from urllib.parse import urlparse

from seed_data import TOOLS

GROUND_TRUTH_PATH = Path(__file__).with_name("ground_truth.json")
if not GROUND_TRUTH_PATH.exists():
    raise RuntimeError("Missing local ground_truth.json. Copy it from your original working folder; never commit or upload it.")
CASES = json.loads(GROUND_TRUTH_PATH.read_text(encoding="utf-8"))

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "local-change-me")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://review_lab:review_lab_local_only@127.0.0.1:3306/review_lab?charset=utf8mb4",
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)
CSRFProtect(app)


class ReviewTool(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(40), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    kind = db.Column(db.String(100), nullable=False)


class BenchmarkCase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(30), unique=True, nullable=False)
    title = db.Column(db.String(180), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    severity = db.Column(db.String(20), nullable=False)
    target = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text, nullable=False)
    fixture = db.Column(db.String(200), nullable=False)


class ReviewRun(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tool_id = db.Column(db.Integer, db.ForeignKey("review_tool.id"), nullable=False)
    case_id = db.Column(db.Integer, db.ForeignKey("benchmark_case.id"), nullable=False)
    pr_url = db.Column(db.String(500), nullable=True)
    expected_found = db.Column(db.Boolean, nullable=False)
    additional_valid = db.Column(db.Integer, nullable=False, default=0)
    false_positives = db.Column(db.Integer, nullable=False, default=0)
    duplicates = db.Column(db.Integer, nullable=False, default=0)
    duration_seconds = db.Column(db.Integer, nullable=True)
    actionability = db.Column(db.Integer, nullable=False)
    clarity = db.Column(db.Integer, nullable=False)
    severity_accuracy = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    tool = db.relationship("ReviewTool")
    case = db.relationship("BenchmarkCase")
    __table_args__ = (
        CheckConstraint("additional_valid >= 0", name="ck_run_additional_valid_nonnegative"),
        CheckConstraint("false_positives >= 0", name="ck_run_false_positives_nonnegative"),
        CheckConstraint("duplicates >= 0", name="ck_run_duplicates_nonnegative"),
        CheckConstraint("actionability BETWEEN 1 AND 5", name="ck_run_actionability_range"),
        CheckConstraint("clarity BETWEEN 1 AND 5", name="ck_run_clarity_range"),
        CheckConstraint("severity_accuracy BETWEEN 1 AND 5", name="ck_run_severity_accuracy_range"),
        UniqueConstraint("tool_id", "case_id", name="uq_one_run_per_tool_case"),
    )


def seed_database():
    for slug, name, kind in TOOLS:
        if not ReviewTool.query.filter_by(slug=slug).first():
            db.session.add(ReviewTool(slug=slug, name=name, kind=kind))
    for item in CASES:
        if not BenchmarkCase.query.filter_by(key=item["key"]).first():
            db.session.add(BenchmarkCase(**item))
    db.session.commit()


def score_for(tool, cases, runs):
    tool_runs = [run for run in runs if run.tool_id == tool.id]
    if not tool_runs:
        return {"tool": tool, "count": 0, "precision": None, "recall": None, "f1": None, "avg_rating": None, "avg_duration": None, "runs": []}
    tp = sum(int(run.expected_found) + run.additional_valid for run in tool_runs)
    fp = sum(run.false_positives for run in tool_runs)
    expected = len(tool_runs)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = sum(int(run.expected_found) for run in tool_runs) / expected
    f1 = (2 * precision * recall / (precision + recall)) if precision + recall else 0.0
    rating = sum((run.actionability + run.clarity + run.severity_accuracy) / 3 for run in tool_runs) / len(tool_runs)
    durations = [run.duration_seconds for run in tool_runs if run.duration_seconds is not None]
    return {
        "tool": tool,
        "count": len(tool_runs),
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "avg_rating": rating,
        "avg_duration": round(sum(durations) / len(durations)) if durations else None,
        "runs": sorted(tool_runs, key=lambda run: run.created_at, reverse=True),
    }


@app.get("/")
def dashboard():
    tools = ReviewTool.query.order_by(ReviewTool.name).all()
    cases = BenchmarkCase.query.order_by(BenchmarkCase.key).all()
    runs = ReviewRun.query.all()
    scores = [score_for(tool, cases, runs) for tool in tools]
    return render_template("dashboard.html", tools=tools, cases=cases, scores=scores, runs=sorted(runs, key=lambda run: run.created_at, reverse=True))


@app.get("/export.csv")
def export_csv():
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(["tool", "case", "category", "expected_found", "additional_valid", "false_positives", "duplicates", "duration_seconds", "actionability", "clarity", "severity_accuracy", "pr_url", "notes"])
    for run in ReviewRun.query.order_by(ReviewRun.created_at).all():
        writer.writerow([run.tool.name, run.case.key, run.case.category, run.expected_found, run.additional_valid, run.false_positives, run.duplicates, run.duration_seconds, run.actionability, run.clarity, run.severity_accuracy, run.pr_url or "", run.notes or ""])
    return Response(output.getvalue(), mimetype="text/csv", headers={"Content-Disposition": "attachment; filename=review-lab-results.csv"})


@app.post("/runs")
def add_run():
    try:
        tool_id = int(request.form["tool_id"])
        case_id = int(request.form["case_id"])
        additional_valid = int(request.form.get("additional_valid", "0"))
        false_positives = int(request.form.get("false_positives", "0"))
        duplicates = int(request.form.get("duplicates", "0"))
        duration = request.form.get("duration_seconds", "").strip()
        duration_seconds = int(duration) if duration else None
        actionability = int(request.form["actionability"])
        clarity = int(request.form["clarity"])
        severity_accuracy = int(request.form["severity_accuracy"])
        expected_raw = request.form.get("expected_found")
        if expected_raw not in ("yes", "no"):
            raise ValueError("Choose whether the target issue was found.")
        expected_found = expected_raw == "yes"
        pr_url = request.form.get("pr_url", "").strip()
        if pr_url:
            parsed_url = urlparse(pr_url)
            if parsed_url.scheme != "https" or parsed_url.netloc != "github.com" or "/pull/" not in parsed_url.path:
                raise ValueError("Use a GitHub pull request URL (https://github.com/owner/repo/pull/number).")
        if not ReviewTool.query.get(tool_id) or not BenchmarkCase.query.get(case_id):
            raise ValueError("Select a valid tool and benchmark case.")
        if min(additional_valid, false_positives, duplicates) < 0 or (duration_seconds is not None and duration_seconds < 0):
            raise ValueError("Counts and duration cannot be negative.")
        if any(value not in range(1, 6) for value in (actionability, clarity, severity_accuracy)):
            raise ValueError("Ratings must be between 1 and 5.")
        run = ReviewRun(
            tool_id=tool_id,
            case_id=case_id,
            pr_url=pr_url or None,
            expected_found=expected_found,
            additional_valid=additional_valid,
            false_positives=false_positives,
            duplicates=duplicates,
            duration_seconds=duration_seconds,
            actionability=actionability,
            clarity=clarity,
            severity_accuracy=severity_accuracy,
            notes=request.form.get("notes", "").strip()[:2000] or None,
        )
        db.session.add(run)
        db.session.commit()
        flash("Review result saved.", "success")
    except (KeyError, ValueError) as error:
        db.session.rollback()
        flash(str(error) or "Please check the form values.", "error")
    except Exception:
        db.session.rollback()
        flash("A result already exists for this tool and case, or the database rejected the entry.", "error")
    return redirect(url_for("dashboard"))


@app.post("/runs/<int:run_id>/delete")
def delete_run(run_id):
    run = db.session.get(ReviewRun, run_id)
    if run:
        db.session.delete(run)
        db.session.commit()
        flash("Review result deleted.", "success")
    return redirect(url_for("dashboard"))


def initialize():
    with app.app_context():
        db.create_all()
        seed_database()


if __name__ == "__main__":
    initialize()
    app.run(host="0.0.0.0", port=5000, debug=False)
