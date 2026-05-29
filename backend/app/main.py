import ast
import hashlib
import os
import resource
import secrets
import subprocess
import tempfile
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, EmailStr, Field

from .db import get_conn, init_db

PENDING_REVIEW_FEEDBACK = "待点评"
PBKDF2_ITERATIONS = 390000
CODE_EXECUTION_TIMEOUT_SECONDS = 2


@asynccontextmanager
async def lifespan(app_instance: FastAPI):
    _ = app_instance
    init_db()
    yield


app = FastAPI(title="Python Learning Website API", version="0.1.0", lifespan=lifespan)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    nickname: str = Field(min_length=2, max_length=50)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class CourseCreateRequest(BaseModel):
    title: str
    track: str = "core"
    level: str = "rookie"


class ProblemCreateRequest(BaseModel):
    title: str
    difficulty: str = "easy"
    description: str
    starter_code: str
    testcases: list[dict]


class RunCodeRequest(BaseModel):
    code: str
    stdin: str = ""


class SubmissionRequest(BaseModel):
    code: str


class PostCreateRequest(BaseModel):
    title: str
    content: str


class CommentCreateRequest(BaseModel):
    content: str


class ProjectCreateRequest(BaseModel):
    title: str
    intro: str


class ProjectSubmitRequest(BaseModel):
    repo_url: str
    demo_url: str


def hash_password(raw_password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", raw_password.encode("utf-8"), salt.encode("utf-8"), PBKDF2_ITERATIONS).hex()
    return f"{salt}${digest}"


def verify_password(raw_password: str, encoded_password: str) -> bool:
    try:
        salt, digest = encoded_password.split("$", 1)
    except ValueError:
        return False
    candidate = hashlib.pbkdf2_hmac("sha256", raw_password.encode("utf-8"), salt.encode("utf-8"), PBKDF2_ITERATIONS).hex()
    return secrets.compare_digest(candidate, digest)


def _limit_resources() -> None:
    # 2s CPU / 256MB memory cap to limit per-run compute cost and reduce abuse risk.
    resource.setrlimit(resource.RLIMIT_CPU, (CODE_EXECUTION_TIMEOUT_SECONDS, CODE_EXECUTION_TIMEOUT_SECONDS))
    resource.setrlimit(resource.RLIMIT_AS, (256 * 1024 * 1024, 256 * 1024 * 1024))


def validate_user_code(code: str) -> Optional[str]:
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return str(exc)

    forbidden_calls = {"eval", "exec", "__import__", "open", "compile"}
    forbidden_modules = {
        "os",
        "sys",
        "subprocess",
        "socket",
        "pathlib",
        "shutil",
        "ctypes",
        "multiprocessing",
        "threading",
        "pickle",
        "marshal",
        "requests",
        "urllib",
        "importlib",
    }

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            module_names = [alias.name.split(".")[0] for alias in node.names]
            if isinstance(node, ast.ImportFrom) and node.module:
                module_names.append(node.module.split(".")[0])
            if any(name in forbidden_modules for name in module_names):
                return "Import of unsafe module is not allowed"
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in forbidden_calls:
                return f"Call to `{node.func.id}` is not allowed"
            if isinstance(node.func, ast.Attribute) and node.func.attr in {"system", "popen"}:
                return f"Call to `{node.func.attr}` is not allowed"
    return None


def execute_python(code: str, stdin: str = "") -> dict:
    if os.name != "posix":
        return {"status": "runtime_error", "stdout": "", "stderr": "Execution is only enabled on POSIX runtime"}
    validation_error = validate_user_code(code)
    if validation_error:
        return {"status": "runtime_error", "stdout": "", "stderr": validation_error}

    with tempfile.TemporaryDirectory() as tmp_dir:
        process = subprocess.run(
            ["python", "-I", "-S", "-c", code],
            input=stdin,
            text=True,
            capture_output=True,
            timeout=CODE_EXECUTION_TIMEOUT_SECONDS,
            cwd=tmp_dir,
            preexec_fn=_limit_resources,
            env={"PYTHONIOENCODING": "utf-8"},
        )
        error_message = "Runtime error" if process.returncode != 0 else ""
        return {
            "status": "ok" if process.returncode == 0 else "runtime_error",
            "stdout": process.stdout,
            "stderr": error_message,
        }


def get_current_user(authorization: Optional[str] = Header(default=None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing token")
    token = authorization.split(" ", 1)[1]
    with get_conn() as conn:
        row = conn.execute(
            "SELECT users.id, users.email, users.nickname FROM sessions JOIN users ON users.id=sessions.user_id WHERE sessions.token=?",
            (token,),
        ).fetchone()
    if not row:
        raise HTTPException(status_code=401, detail="Invalid token")
    return dict(row)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/auth/register")
def register(payload: RegisterRequest):
    with get_conn() as conn:
        exists = conn.execute("SELECT id FROM users WHERE email=?", (payload.email,)).fetchone()
        if exists:
            raise HTTPException(status_code=400, detail="Email already exists")
        conn.execute(
            "INSERT INTO users(email,password_hash,nickname,level,created_at,updated_at) VALUES(?,?,?,?,?,?)",
            (
                payload.email,
                hash_password(payload.password),
                payload.nickname,
                "rookie",
                now_iso(),
                now_iso(),
            ),
        )
    return {"message": "registered"}


@app.post("/api/auth/login")
def login(payload: LoginRequest):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id,password_hash FROM users WHERE email=?", (payload.email,)
        ).fetchone()
        if not row or not verify_password(payload.password, row["password_hash"]):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        token = secrets.token_urlsafe(32)
        conn.execute("INSERT INTO sessions(user_id,token,created_at) VALUES(?,?,?)", (row["id"], token, now_iso()))
    return {"access_token": token, "token_type": "bearer"}


@app.get("/api/learning-path/recommendation")
def recommend_path(user=Depends(get_current_user)):
    with get_conn() as conn:
        completed = conn.execute(
            "SELECT COUNT(*) AS c FROM enrollments WHERE user_id=? AND progress>=100", (user["id"],)
        ).fetchone()["c"]
    next_step = "L0 启蒙班" if completed == 0 else "L1 基础班" if completed < 2 else "L2 实战班"
    return {"user": user["nickname"], "next_step": next_step}


@app.post("/api/courses")
def create_course(payload: CourseCreateRequest, user=Depends(get_current_user)):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO courses(title,track,level,status,created_at) VALUES(?,?,?,?,?)",
            (payload.title, payload.track, payload.level, "published", now_iso()),
        )
    return {"id": cur.lastrowid, "title": payload.title}


@app.get("/api/courses")
def list_courses():
    with get_conn() as conn:
        rows = conn.execute("SELECT id,title,track,level,status FROM courses ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]


@app.post("/api/courses/{course_id}/enroll")
def enroll_course(course_id: int, user=Depends(get_current_user)):
    with get_conn() as conn:
        exists = conn.execute(
            "SELECT id FROM enrollments WHERE user_id=? AND course_id=?", (user["id"], course_id)
        ).fetchone()
        if not exists:
            conn.execute(
                "INSERT INTO enrollments(user_id,course_id,progress,completed_at) VALUES(?,?,?,NULL)",
                (user["id"], course_id, 0),
            )
    return {"message": "enrolled"}


@app.patch("/api/courses/{course_id}/progress")
def update_progress(course_id: int, progress: int, user=Depends(get_current_user)):
    # clamp to valid completion range [0, 100] for idempotent client updates
    progress = max(0, min(100, progress))
    completed_at = now_iso() if progress == 100 else None
    with get_conn() as conn:
        conn.execute(
            "UPDATE enrollments SET progress=?, completed_at=? WHERE user_id=? AND course_id=?",
            (progress, completed_at, user["id"], course_id),
        )
    return {"course_id": course_id, "progress": progress}


@app.post("/api/code/run")
def run_code(payload: RunCodeRequest, user=Depends(get_current_user)):
    return execute_python(payload.code, payload.stdin)


@app.post("/api/problems")
def create_problem(payload: ProblemCreateRequest, user=Depends(get_current_user)):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO problems(title,difficulty,tags,description,input_spec,output_spec,starter_code) VALUES(?,?,?,?,?,?,?)",
            (payload.title, payload.difficulty, "python", payload.description, "stdin", "stdout", payload.starter_code),
        )
        problem_id = cur.lastrowid
        for tc in payload.testcases:
            conn.execute(
                "INSERT INTO problem_testcases(problem_id,input_data,expected_output,is_hidden) VALUES(?,?,?,?)",
                (problem_id, tc.get("input", ""), tc.get("output", ""), 0),
            )
    return {"id": problem_id}


@app.post("/api/problems/{problem_id}/submit")
def submit(problem_id: int, payload: SubmissionRequest, user=Depends(get_current_user)):
    with get_conn() as conn:
        testcases = conn.execute(
            "SELECT id,input_data,expected_output FROM problem_testcases WHERE problem_id=? ORDER BY id", (problem_id,)
        ).fetchall()
        if not testcases:
            raise HTTPException(status_code=404, detail="No testcases")

        cur = conn.execute(
            "INSERT INTO submissions(user_id,problem_id,code,language,status,run_time_ms,memory_kb,created_at) VALUES(?,?,?,?,?,?,?,?)",
            (user["id"], problem_id, payload.code, "python", "pending", None, None, now_iso()),
        )
        submission_id = cur.lastrowid

        all_passed = True
        for tc in testcases:
            result = execute_python(payload.code, tc["input_data"])
            actual_output = result["stdout"].strip()
            passed = result["status"] == "ok" and actual_output == tc["expected_output"].strip()
            all_passed = all_passed and passed
            conn.execute(
                "INSERT INTO submission_results(submission_id,testcase_id,passed,actual_output,error_msg) VALUES(?,?,?,?,?)",
                (submission_id, tc["id"], int(passed), actual_output, result["stderr"]),
            )

        status = "accepted" if all_passed else "wrong_answer"
        conn.execute("UPDATE submissions SET status=? WHERE id=?", (status, submission_id))
        if not all_passed:
            conn.execute(
                "INSERT INTO wrong_questions(user_id,problem_id,wrong_count,last_wrong_at) VALUES(?,?,1,?) "
                "ON CONFLICT(user_id,problem_id) DO UPDATE SET wrong_count=wrong_count+1,last_wrong_at=excluded.last_wrong_at",
                (user["id"], problem_id, now_iso()),
            )

        result_rows = conn.execute(
            "SELECT testcase_id,passed,actual_output FROM submission_results WHERE submission_id=? ORDER BY testcase_id",
            (submission_id,),
        ).fetchall()

    return {"submission_id": submission_id, "status": status, "results": [dict(r) for r in result_rows]}


@app.post("/api/projects")
def create_project(payload: ProjectCreateRequest, user=Depends(get_current_user)):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO projects(title,level,track,intro,estimated_hours,status) VALUES(?,?,?,?,?,?)",
            (payload.title, "middle", "web", payload.intro, 12, "published"),
        )
    return {"id": cur.lastrowid, "title": payload.title}


@app.post("/api/projects/{project_id}/submit")
def submit_project(project_id: int, payload: ProjectSubmitRequest, user=Depends(get_current_user)):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO project_submissions(user_id,project_id,repo_url,demo_url,score,feedback,submitted_at) VALUES(?,?,?,?,?,?,?)",
            (user["id"], project_id, payload.repo_url, payload.demo_url, 0, PENDING_REVIEW_FEEDBACK, now_iso()),
        )
    return {"id": cur.lastrowid}


@app.post("/api/community/posts")
def create_post(payload: PostCreateRequest, user=Depends(get_current_user)):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO posts(user_id,title,content,post_type,views,likes,created_at) VALUES(?,?,?,?,?,?,?)",
            (user["id"], payload.title, payload.content, "question", 0, 0, now_iso()),
        )
    return {"id": cur.lastrowid}


@app.get("/api/community/posts")
def list_posts():
    with get_conn() as conn:
        rows = conn.execute("SELECT id,user_id,title,content,views,likes,created_at FROM posts ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]


@app.post("/api/community/posts/{post_id}/comments")
def add_comment(post_id: int, payload: CommentCreateRequest, user=Depends(get_current_user)):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO comments(post_id,user_id,content,parent_id,created_at) VALUES(?,?,?,?,?)",
            (post_id, user["id"], payload.content, None, now_iso()),
        )
    return {"id": cur.lastrowid}


@app.get("/api/users/me/dashboard")
def dashboard(user=Depends(get_current_user)):
    with get_conn() as conn:
        progress = conn.execute(
            "SELECT COALESCE(AVG(progress),0) AS avg_progress, COUNT(*) AS enrolled FROM enrollments WHERE user_id=?",
            (user["id"],),
        ).fetchone()
        wrong = conn.execute(
            "SELECT COALESCE(SUM(wrong_count),0) AS wrong_total FROM wrong_questions WHERE user_id=?",
            (user["id"],),
        ).fetchone()["wrong_total"]
    return {
        "nickname": user["nickname"],
        "enrolled_courses": progress["enrolled"],
        "avg_course_progress": round(float(progress["avg_progress"]), 2),
        "wrong_questions": wrong,
    }
