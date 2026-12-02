"""Flask web interface (Member B)."""
import os

from flask import Flask, render_template, request

from modules import interview, planner, progress, quiz, skills, tracker
from modules.validators import CATEGORIES, ValidationError, validate_category

app = Flask(__name__)
app.config["RESULTS_PATH"] = os.environ.get(
    "RESULTS_PATH", os.path.join(app.root_path, "data", "results.json")
)

LABELS = {"aptitude": "Aptitude", "coding": "Coding", "technical": "Technical", "hr": "HR"}


@app.template_filter("label")
def label_filter(value):
    return LABELS.get(value, str(value).capitalize())


@app.context_processor
def inject_globals():
    return {"TOPICS": planner.TOPICS, "ALL_CATEGORIES": CATEGORIES}


def error_page(message, status=400):
    return render_template("error.html", message=message, status=status), status


def read_results():
    """Return saved results, or None if the file cannot be read."""
    try:
        return tracker.load_results(app.config["RESULTS_PATH"])
    except (OSError, ValueError):
        return None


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


@app.route("/assess", methods=["GET", "POST"])
def assess():
    submitted = request.method == "POST"
    form = request.form if submitted else {}
    values = {c: slider_value(form.get(c)) for c in CATEGORIES}
    values["days"] = form.get("days", "30")
    values["hours"] = form.get("hours", "2")
    context = {"values": values, "submitted": submitted}
    if not submitted:
        return render_template("assess.html", **context)
    ratings = {c: form.get(c) for c in CATEGORIES}
    try:
        analysis = skills.analyse_skills(ratings)
        plan = planner.generate_plan(ratings, form.get("days"), form.get("hours"))
    except ValidationError as error:
        return render_template("assess.html", error=str(error), **context), 400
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
            questions = quiz.get_quiz(category, 5, bank)
            return render_template("quiz.html", category=category, questions=questions)
        ids = request.form.getlist("qid")
        questions = quiz.get_questions_by_ids(bank, ids, category)
        if not questions:
            raise ValidationError("No valid questions were submitted. Start a new quiz and answer at least one question.")
        answers = {q["id"]: request.form.get("q_" + q["id"]) for q in questions}
        result = quiz.score_quiz(questions, answers)
        tracker.log_result(category, result["score"], result["total"], app.config["RESULTS_PATH"])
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
