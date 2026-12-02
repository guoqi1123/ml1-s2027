"""Build the static course site from its public term data and reference catalogs."""

from argparse import ArgumentParser
from collections import defaultdict
from html import escape
import json
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent


def read_data(name):
    return json.loads((ROOT / "data" / f"{name}.json").read_text(encoding="utf-8"))


COURSE = read_data("course")
LECTURES = read_data("lectures")
RESOURCES = read_data("resources")
RESOURCE_INDEX = {item["id"]: item for group in RESOURCES.values() for item in group}
TERM = COURSE["term"]
BRIGHTSPACE = COURSE["brightspace"]

RESOURCES_PAGES = {
    "tutorial.html": ("Tutorials", "Review the mathematics and Python used in the course.", (
        "tutorial-python-basics", "tutorial-linear-algebra", "tutorial-probability",
        "tutorial-regression", "tutorial-optimization", "tutorial-image-processing",
        "tutorial-numpy-matrices", "tutorial-plotting",
    )),
    "python.html": ("Python", "Set up a notebook environment and look up programming examples.", (
        "python-guide", "colab", "matlab-python", "tutorial-python-basics", "tutorial-numpy-matrices",
        "tutorial-plotting", "tutorial-image-processing",
    )),
    "cvx.html": ("Convex optimization", "Review constrained optimization and work through CVXPY examples.", (
        "cvxpy", "tutorial-optimization", "demo-cvx", "demo-constrained-optimization", "demo-gradient-descent",
    )),
    "latex.html": ("LaTeX", "Use these guides and templates to typeset equations and reports.", (
        "latex-guide", "latex-homework-template", "latex-homework-example",
    )),
    "notes.html": ("Lecture notes and readings", "Reference notes and readings from prior offerings.", (
        "notes-background", "notes-regression", "notes-classification", "notes-learning-theory",
        "diffusion-tutorial", "probability-book", "regression-chapter",
    )),
}

def slug(text):
    return "-".join(text.lower().split())


def group_by(entries, field):
    groups = defaultdict(list)
    for entry in entries:
        groups[entry[field]].append(entry)
    return groups


class Page:
    def __init__(self, path, active=None):
        self.path = PurePosixPath(path)
        self.prefix = "../" * (len(self.path.parts) - 1)
        self.active = path if active is None else active

    def url(self, target):
        parsed = urlsplit(target)
        if (parsed.scheme == "https" and parsed.netloc) or (parsed.scheme == "mailto" and parsed.path):
            return escape(target, quote=True)
        if parsed.scheme or parsed.netloc or parsed.path.startswith("/") or ".." in PurePosixPath(parsed.path).parts:
            raise ValueError(f"Unsupported course link {target!r}")
        if not parsed.path:
            return escape(target, quote=True)
        return escape(self.prefix + target, quote=True)

    def link(self, label, target, css="", heading=""):
        attrs = f' class="{css}"' if css else ""
        if heading:
            attrs += f' aria-label="{escape(heading, quote=True)}"'
        return f'<a{attrs} href="{self.url(target)}">{escape(label)}</a>'

    def nav_link(self, label, target, active):
        attr = ' aria-current="page"' if self.active == active else ""
        return f'<a{attr} href="{self.url(target)}">{escape(label)}</a>'

    def navigation(self):
        assignments = "".join(
            self.nav_link(label, f"assignments/{name}.html", f"assignments/{name}.html")
            for name, label in (("homeworks", "Homework"), ("project", "Project"), ("quiz", "Quizzes and exams"))
        )
        resources = "".join(
            self.nav_link(label, f"resources/{name}.html", f"resources/{name}.html")
            for name, label in (("tutorial", "Tutorials"), ("notes", "Lecture notes"), ("python", "Python"),
                                ("cvx", "Convex optimization"), ("latex", "LaTeX"))
        )
        return f"""
        <a class="site-brand" href="{self.url('index.html')}">
          <span class="course-code">ECE 50024</span>
          <strong>Machine Learning</strong>
          <span>{escape(TERM)}</span>
        </a>
        <nav class="site-nav" aria-label="Course navigation">
          {self.nav_link("Schedule and materials", "schedule/", "schedule/index.html")}
          {self.nav_link("Course information", "info/", "info/index.html")}
          <div class="nav-group">
            {self.nav_link("Assignments", "assignments/", "assignments/index.html")}
            <div class="nav-sub">{assignments}</div>
          </div>
          <div class="nav-group">
            {self.nav_link("Resources", "resources/", "resources/index.html")}
            <div class="nav-sub">{resources}</div>
          </div>
          {self.nav_link("Policies", "policies/", "policies/index.html")}
        </nav>
        <div class="sidebar-portal">{self.link("Purdue Brightspace", BRIGHTSPACE)}</div>
        """

    def html(self, title, description, content):
        intro = f'<p class="intro">{escape(description)}</p>' if self.active != "schedule/index.html" else ""
        return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(description, quote=True)}">
  <title>{escape(title)} | ECE 50024 Machine Learning</title>
  <link rel="stylesheet" href="{self.url('styles.css')}">
  <script src="{self.url('filter.js')}" defer></script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <div class="site-layout">
    <aside class="site-sidebar">{self.navigation()}</aside>
    <div class="page">
      <main id="main" tabindex="-1">
        <header class="page-header">
          <p class="page-context">Purdue University · {escape(TERM)}</p>
          <h1>{escape(title)}</h1>
          {intro}
        </header>
        {content}
      </main>
      <footer class="page-footer">ECE 50024 · {escape(TERM)} · {self.link("Purdue ECE", "https://engineering.purdue.edu/ECE")}</footer>
    </div>
  </div>
</body>
</html>
"""


def filters(label):
    return f"""
    <div class="filters" data-filter hidden>
      <label for="filter">{escape(label)}</label>
      <input type="search" id="filter" autocomplete="off">
      <span class="filter-count" role="status"></span>
    </div>
    <p class="empty" data-empty hidden>No matching entries. Clear the filter to see the full list.</p>
    """


def lecture_row(page, lecture, practice_only=False, supplements=True):
    number, title = lecture["number"], lecture["title"]
    materials = []
    if not practice_only and lecture["slides"]:
        materials.append(page.link("Slides", lecture["slides"], "material-link", f"Slides for lecture {number}, {title}"))
    if lecture["practice"]:
        homework = lecture["practiceNumber"]
        author = lecture.get("practiceSource", "Stanley H. Chan")
        materials.append(page.link(f"HW {homework}", lecture["practice"], "material-link",
                                   f"Homework {homework} on {title}, prior offering by {author}"))
    extra = lecture.get("resources", []) if supplements else []
    support = []
    for item in extra:
        target = item["url"]
        if target.startswith("resources/#"):
            target = RESOURCE_INDEX[urlsplit(target).fragment]["url"]
        support.append(page.link(item["label"], target))
    support = "".join(support)
    keywords = " ".join((f"lecture {number} lecture {number:02} L{number:02}", title, lecture["unit"],
                         lecture.get("keywords", ""),
                         f"homework {lecture['practiceNumber']} hw {lecture['practiceNumber']} hw{lecture['practiceNumber']}" if lecture["practice"] else "",
                         *(item["label"] for item in extra)))
    tag = f'<span class="lesson-tag">Lecture {number:02}</span>'
    materials_cell = f'<td><div class="material-links">{"".join(materials)}</div></td>' if materials else "<td></td>"
    support_cell = f'<td><div class="reading-links">{support}</div></td>' if support else "<td></td>"
    if not supplements:
        support_cell = ""
    return f"""
      <tr id="lecture-{number:02}" data-entry="{escape(keywords, quote=True)}">
        <th scope="row">{tag}{escape(title)}</th>
        {materials_cell}
        {support_cell}
      </tr>"""


def lecture_catalog(page, practice_only=False):
    lectures = [lecture for lecture in LECTURES if lecture["practice"]] if practice_only else LECTURES
    groups = group_by(lectures, "unit")
    units = []
    for unit, entries in groups.items():
        third_col = "" if practice_only else '<col class="supplement-col">'
        third_header = "" if practice_only else '<th scope="col">Readings and demos</th>'
        material_header = "Handout" if practice_only else "Slides and handouts"
        rows = "".join(lecture_row(page, entry, practice_only, not practice_only) for entry in entries)
        units.append(f"""
        <section class="unit" data-unit id="{slug(unit)}">
          <h3>{escape(unit)}</h3>
          <table class="materials" aria-label="{escape(unit, quote=True)}">
            <colgroup><col class="topic-col"><col class="handout-col">{third_col}</colgroup>
            <thead><tr><th scope="col">Topic</th><th scope="col">{material_header}</th>{third_header}</tr></thead>
            <tbody>{rows}</tbody>
          </table>
        </section>""")
    jumps = "".join(page.link(unit, f"#{slug(unit)}") for unit in groups)
    catalog_title = "Practice handouts from prior offerings" if practice_only else "Lecture materials from prior offerings"
    chan = "The other handouts are by Stanley H. Chan." if practice_only else "The slide decks and other handouts are by Stanley H. Chan."
    attribution = f"HW 0 is Qi Guo’s earlier diagnostic handout. {chan}"
    filter_label = "Find a practice handout" if practice_only else "Find a lecture or topic"
    return f"""
    <section data-catalog aria-labelledby="reference-heading">
      <h2 id="reference-heading">{catalog_title}</h2>
      <p class="compact muted">{attribution}</p>
      {filters(filter_label)}
      <nav class="jump-links" aria-label="Jump to a topic">{jumps}</nav>
      {"".join(units)}
    </section>"""


def current_schedule(page):
    if not COURSE["schedule"]:
        return """
        <div class="release-status">
          <strong>Spring 2027 lecture schedule</strong>
          <p>Dated lecture topics and materials will appear here as they are posted. The reference materials below are available now.</p>
        </div>"""
    weeks = []
    for week, entries in group_by(COURSE["schedule"], "week").items():
        rows = []
        for entry in entries:
            materials = "".join(page.link(item["label"], item["url"], "material-link") for item in entry.get("links", []))
            rows.append(f"""
            <tr>
              <td>{escape(entry["date"])}</td>
              <th scope="row">{escape(entry["topic"])}</th>
              <td><div class="material-links">{materials}</div></td>
            </tr>""")
        weeks.append(f"""
        <section class="unit">
          <h3>Week {escape(str(week))}</h3>
          <table class="materials current-table" aria-label="Week {escape(str(week), quote=True)}">
            <colgroup><col class="date-col"><col class="topic-col"><col class="handout-col"></colgroup>
            <thead><tr><th scope="col">Date</th><th scope="col">Topic</th><th scope="col">Materials</th></tr></thead>
            <tbody>{"".join(rows)}</tbody>
          </table>
        </section>""")
    return f'<section aria-labelledby="current-heading"><h2 id="current-heading">{escape(TERM)} schedule</h2>{"".join(weeks)}</section>'


def content_list(page, entries):
    items = []
    for entry in entries:
        label = page.link(entry["label"], entry["url"]) if entry.get("url") else f'<strong>{escape(entry["label"])}</strong>'
        date = f'<span class="lesson-tag">{escape(entry["date"])}</span>' if entry.get("date") else ""
        description = f'<p>{escape(entry["description"])}</p>' if entry.get("description") else ""
        items.append(f"<li>{date}{label}{description}</li>")
    return f'<ul class="list">{"".join(items)}</ul>'


def term_items(page, key, empty):
    if not COURSE[key]:
        return f'<p class="empty">{escape(empty)}</p>'
    return content_list(page, COURSE[key])


def schedule_page(page):
    notices = ""
    if COURSE["announcements"]:
        notices = f'<section><h2>Announcements</h2>{content_list(page, COURSE["announcements"])}</section>'
    return notices + current_schedule(page) + lecture_catalog(page)


def facts(items):
    pairs = "".join(f"<dt>{escape(label)}</dt><dd>{value}</dd>" for label, value in items)
    return f'<dl class="facts">{pairs}</dl>'


def course_information(page):
    instructor = COURSE["instructor"]
    syllabus = page.link(f"{TERM} syllabus", COURSE["syllabus"]) if COURSE["syllabus"] else "Forthcoming"
    meetings = COURSE["meetings"] or []
    section_info = content_list(page, meetings) if meetings else '<p class="empty">Meeting times and rooms are forthcoming.</p>'
    details = facts([
        ("Instructor", page.link(instructor["name"], instructor["profile"])),
        ("Email", page.link(instructor["email"], "mailto:" + instructor["email"])),
        ("Credits", str(COURSE["creditHours"])),
        ("Teaching assistants", escape(COURSE["teachingAssistants"] or "Forthcoming")),
        ("Office hours", escape(COURSE["officeHours"] or "Forthcoming")),
        ("Syllabus", syllabus),
    ])
    dates = facts((entry["label"], escape(entry["date"])) for entry in COURSE["termDates"])
    return f"""
    <section><h2>Staff and syllabus</h2>{details}</section>
    <section><h2>Class meetings</h2>{section_info}</section>
    <section>
      <h2>Course description</h2>
      <p>Study the mathematics behind regression, classification, optimization, generative models, and generalization. The course uses geometry, probability, and computation to explain how models work and where they fail.</p>
      <p>Review linear algebra, probability, and basic Python before class. {page.link("Preparation materials", "resources/tutorial.html")} · {page.link("Purdue course catalog", COURSE["catalog"])}</p>
    </section>
    <section>
      <h2>Purdue academic calendar</h2>
      {dates}
      <p>{page.link("Registrar’s academic calendar", COURSE["calendar"])}</p>
    </section>"""


def assignments_home(page):
    return content_list(page, [
        {"label": "Homework", "url": "assignments/homeworks.html", "description": "Current handouts and due dates, plus practice from prior offerings."},
        {"label": "Project", "url": "assignments/project.html", "description": "Project instructions, milestones, and the rubric when posted."},
        {"label": "Quizzes and exams", "url": "assignments/quiz.html", "description": "Dates, coverage, and assessment instructions when posted."},
    ])


def homework_page(page):
    homework = term_items(page, "homework", "Spring 2027 handouts and deadlines will appear here as they are posted.")
    return f"<section><h2>Current homework</h2>{homework}</section>" + lecture_catalog(page, practice_only=True)


def project_page(page):
    project = term_items(page, "project", "The Spring 2027 project instructions, milestones, and rubric are forthcoming.")
    prior = COURSE["priorProject"]
    return f"""
    <section><h2>Current project</h2>{project}</section>
    <section>
      <h2>Prior project example</h2>
      <p>{page.link(prior["label"], prior["url"])}</p>
      <p class="compact muted">A prior assignment on analyzing the optimization landscape of a simple inverse problem.</p>
    </section>"""


def assessment_page(page):
    assessment = term_items(page, "assessments", "Spring 2027 assessment dates, coverage, and instructions are forthcoming.")
    return f"""
    <section><h2>Assessment schedule</h2>{assessment}</section>
    <section><h2>Grades</h2><p>View your grades in {page.link("Purdue Brightspace", BRIGHTSPACE)}. Course grading policies appear under {page.link("Policies", "policies/")}.</p></section>"""


def policies_page(page):
    current = term_items(page, "policies", "Spring 2027 grading, collaboration, and course-specific policies will appear here with the syllabus.")
    return f"""
    <section><h2>Course policies</h2>{current}</section>
    <section><h2>University resources</h2>{content_list(page, [
      {"label": "Academic integrity", "url": "https://purdue.edu/odos/osrr/resources/documents/academic-integrity.php", "description": "Purdue’s academic integrity guidance."},
      {"label": "Disability Resource Center", "url": "https://www.purdue.edu/drc/", "description": "Information about accommodations and accessibility services."},
      {"label": "Academic calendar", "url": COURSE["calendar"], "description": "University dates and breaks."}
    ])}</section>"""


def resource_list(page, entries):
    items = []
    for entry in entries:
        searchable = f"{entry['title']} {entry['description']}"
        items.append(f"""
      <li id="{escape(entry["id"], quote=True)}" data-entry="{escape(searchable, quote=True)}">
        {page.link(entry["title"], entry["url"])}
        <p>{escape(entry["description"])}</p>
      </li>""")
    return f'<ul class="list">{"".join(items)}</ul>'


def resources_home(page):
    groups = (("tutorials", "Tutorials"), ("demos", "Python demos"), ("references", "Notes, readings, and tools"))
    anchors = "".join(page.link(title, f"#{key}") for key, title in groups)
    lists = "".join(
        f'<section class="reading-section" id="{key}" data-unit><h2>{title}</h2>{resource_list(page, RESOURCES[key])}</section>'
        for key, title in groups
    )
    return f'<div data-catalog>{filters("Find a resource")}<nav class="jump-links" aria-label="Jump to resources">{anchors}</nav>{lists}</div>'


def build():
    pages = [
        ("index.html", "Schedule and materials", "Find lecture slides, practice handouts, readings, and demos by topic.", schedule_page, "schedule/index.html"),
        ("schedule/index.html", "Schedule and materials", "Find lecture slides, practice handouts, readings, and demos by topic.", schedule_page, None),
        ("info/index.html", "Course information", "Staff, class meetings, syllabus, and university dates.", course_information, None),
        ("assignments/index.html", "Assignments", "Find homework, the course project, and assessment information.", assignments_home, None),
        ("assignments/homeworks.html", "Homework", "Handouts, due dates, and practice materials. Submit current work through the instructions for each assignment.", homework_page, None),
        ("assignments/project.html", "Project", "Project instructions, milestones, and evaluation.", project_page, None),
        ("assignments/quiz.html", "Quizzes and exams", "Dates, topics, and instructions for in-class and online assessments.", assessment_page, None),
        ("policies/index.html", "Policies", "Course expectations and Purdue policy resources.", policies_page, None),
        ("resources/index.html", "Resources", "Tutorials, Python demonstrations, lecture notes, and tools for ECE 50024.", resources_home, None),
    ]
    generated = {}
    for path, title, description, body, active in pages:
        page = Page(path, active)
        generated[path] = page.html(title, description, body(page))
    for filename, (title, description, identifiers) in RESOURCES_PAGES.items():
        path = "resources/" + filename
        page = Page(path)
        entries = [RESOURCE_INDEX[item] for item in identifiers]
        generated[path] = page.html(title, description, resource_list(page, entries))
    return generated


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Report generated pages that need to be rebuilt.")
    check = parser.parse_args().check
    stale = []
    for name, contents in build().items():
        contents = "\n".join(line.rstrip() for line in contents.splitlines()) + "\n"
        path = ROOT / name
        if check:
            if not path.is_file() or path.read_text(encoding="utf-8") != contents:
                stale.append(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(contents, encoding="utf-8")
    if stale:
        raise SystemExit("Run python3 build.py to refresh: " + ", ".join(stale))


if __name__ == "__main__":
    main()
