"""Flask web interface (Member B)."""
import os

from flask import Flask, flash, g, redirect, render_template, request, session, url_for

from modules import auth, interview, planner, progress, quiz, skills, tracker
from modules.validators import CATEGORIES, ValidationError, validate_category

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-placementprep-secret-key")
app.config["RESULTS_PATH"] = os.environ.get(
    "RESULTS_PATH", os.path.join(app.root_path, "data", "results.json")
)
app.config["USERS_PATH"] = os.environ.get(
    "USERS_PATH", os.path.join(app.root_path, "data", "users.json")
)

LABELS = {"aptitude": "Aptitude", "coding": "Coding", "technical": "Technical", "hr": "HR"}


@app.template_filter("label")
def label_filter(value):
    return LABELS.get(value, str(value).capitalize())


def get_current_user():
    """Return the signed-in user dict (without password_hash), or None."""
    if hasattr(g, "_current_user"):
        return g._current_user
    email = session.get("user_email")
    if not email:
        g._current_user = None
        return None
    try:
        user = auth.get_user(email, app.config["USERS_PATH"])
    except (OSError, ValueError):
        user = None
    if user:
        g._current_user = {k: v for k, v in user.items() if k != "password_hash"}
    else:
        g._current_user = None
    return g._current_user


@app.context_processor
def inject_globals():
    return {
        "TOPICS": planner.TOPICS,
        "ALL_CATEGORIES": CATEGORIES,
        "QUIZ_COUNT": quiz.QUIZ_QUESTION_COUNT,
        "current_user": get_current_user(),
    }


def error_page(message, status=400):
    return render_template("error.html", message=message, status=status), status


def read_results():
    """Return saved results for the active account (or guest session), or None on error."""
    try:
        all_results = tracker.load_results(app.config["RESULTS_PATH"])
    except (OSError, ValueError):
        return None
    user = get_current_user()
    if user:
        return [r for r in all_results if r.get("user") == user["email"]]
    return [r for r in all_results if not r.get("user")]


def slider_value(raw, default=3):
    """Keep a slider position in the 1-5 range, falling back to a default."""
    try:
        number = int(raw)
    except (TypeError, ValueError):
        return default
    return number if 1 <= number <= 5 else default


@app.route("/")
def index():
    results = read_results() or []
    return render_template("index.html", summary=progress.summarise(results), recent=results[-5:][::-1])


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        if get_current_user():
            return redirect(url_for("index"))
        return render_template("login.html", email="")
    email = request.form.get("email", "")
    password = request.form.get("password", "")
    try:
        user = auth.authenticate_user(email, password, app.config["USERS_PATH"])
    except ValidationError as error:
        return render_template("login.html", error=str(error), email=email.strip()), 400
    except (OSError, ValueError):
        return error_page("Could not verify your account right now. Please try again.", 500)
    session["user_email"] = user["email"]
    flash(f"Welcome back, {user['name']}!", "ok")
    return redirect(url_for("index"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        if get_current_user():
            return redirect(url_for("index"))
        return render_template("register.html", email="", name="")
    name = request.form.get("name", "")
    email = request.form.get("email", "")
    password = request.form.get("password", "")
    confirm = request.form.get("confirm_password")
    try:
        user = auth.register_user(
            email, password, app.config["USERS_PATH"], name=name, confirm_password=confirm
        )
    except ValidationError as error:
        return render_template("register.html", error=str(error), email=email.strip(), name=name.strip()), 400
    except (OSError, ValueError):
        return error_page("Could not save your account details right now. Please try again.", 500)
    session["user_email"] = user["email"]
    flash("Account created! Your details and quiz progress are now saved.", "ok")
    return redirect(url_for("index"))


@app.route("/logout", methods=["GET", "POST"])
def logout():
    session.pop("user_email", None)
    flash("You have been signed out.", "info")
    return redirect(url_for("index"))


@app.route("/assess", methods=["GET", "POST"])
def assess():
    submitted = request.method == "POST"
    user = get_current_user()
    saved_ratings = (user or {}).get("ratings") or {}
    form = request.form if submitted else {}
    values = {
        c: slider_value(form.get(c) if submitted else saved_ratings.get(c))
        for c in CATEGORIES
    }
    values["days"] = form.get("days", (user or {}).get("days", "30"))
    values["hours"] = form.get("hours", (user or {}).get("hours", "2"))
    context = {"values": values, "submitted": submitted}
    if not submitted:
        return render_template("assess.html", **context)
    ratings = {c: form.get(c) for c in CATEGORIES}
    try:
        analysis = skills.analyse_skills(ratings)
        plan = planner.generate_plan(ratings, form.get("days"), form.get("hours"))
    except ValidationError as error:
        return render_template("assess.html", error=str(error), **context), 400
    if user:
        try:
            auth.save_user_assessment(
                user["email"],
                {c: int(values[c]) for c in CATEGORIES},
                values["days"],
                values["hours"],
                app.config["USERS_PATH"],
            )
            g._current_user = None
            delattr(g, "_current_user")
        except (OSError, ValueError):
            pass
    return render_template("assess.html", analysis=analysis, plan=plan, **context)


@app.route("/quiz")
def quiz_home():
    results = read_results() or []
    return render_template("quiz_home.html", summary=progress.summarise(results))


@app.route("/quiz/<category>", methods=["GET", "POST"])
def quiz_page(category):
    try:
        category = validate_category(category)
        bank = quiz.load_questions()
        if request.method == "GET":
            questions = quiz.get_quiz(category, quiz.QUIZ_QUESTION_COUNT, bank)
            return render_template("quiz.html", category=category, questions=questions)
        ids = request.form.getlist("qid")
        questions = quiz.get_questions_by_ids(bank, ids, category)
        if not questions:
            raise ValidationError("No valid questions were submitted. Start a new quiz and answer at least one question.")
        answers = {q["id"]: request.form.get("q_" + q["id"]) for q in questions}
        result = quiz.score_quiz(questions, answers)
        user = get_current_user()
        tracker.log_result(
            category,
            result["score"],
            result["total"],
            app.config["RESULTS_PATH"],
            user=user["email"] if user else None,
        )
        return render_template("quiz.html", category=category, result=result)
    except ValidationError as error:
        return error_page(str(error))
    except (OSError, ValueError):
        return error_page("The app could not read or save your data. Try again in a moment.", 500)


@app.route("/progress")
def progress_page():
    results = read_results()
    if results is None:
        return error_page("Your saved results could not be read. The results file may be damaged.", 500)
    return render_template("progress.html", summary=progress.summarise(results), recent=results[-10:][::-1])


@app.route("/interview")
def interview_page():
    category = request.args.get("category", "hr")
    role = request.args.get("role", "Software Engineer")
    try:
        category = interview.validate_interview_category(category)
        prompts = interview.get_prompts(category, 3)
        ai_prompt = interview.build_ai_prompt(role, category)
    except ValidationError as error:
        return error_page(str(error))
    return render_template("interview.html", category=category, prompts=prompts,
                           ai_prompt=ai_prompt, role=role.strip()[:60],
                           options=interview.INTERVIEW_CATEGORIES)


@app.errorhandler(404)
def not_found(_error):
    return error_page("That page does not exist. Use the menu to go to a section.", 404)


if __name__ == "__main__":
    app.run(debug=True)
