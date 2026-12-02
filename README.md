# ECE 50024 Machine Learning

Purdue University course site for Spring 2027. [GitHub Pages preview](https://guoqi1123.github.io/ml1-s2027/)

## Post or update course materials

| Change | Edit |
| --- | --- |
| Lecture schedule, announcements, homework and due dates, project, quizzes, office hours, policies, and syllabus | `data/course.json` |
| Prior slide decks and practice handouts by topic | `data/lectures.json` |
| Tutorials, Python demos, readings, and tools | `data/resources.json` |
| Page structure and appearance | `build.py` and `styles.css` |

To post a lecture, add an entry to the `schedule` list in `data/course.json`. List entries in week and meeting order.

```json
{
  "week": 1,
  "date": "Jan 11",
  "topic": "Course overview",
  "links": [
    {"label": "Slides", "url": "files/lecture-00.pdf"},
    {"label": "Reading", "url": "https://probability4datascience.com/"}
  ]
}
```

For a homework, project, assessment, or announcement entry, use `label` plus optional `date`, `description`, and `url` fields. For public course files, add the file under `files/` and link to it by its repository-relative path. Use only material cleared for student access and keep homework solutions out of this public repository.

## Preview and publish

Run from the repository root using Python 3.

```sh
python3 build.py
python3 build.py --check
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [localhost:8000](http://localhost:8000/). Commit the data changes, newly added public materials, and regenerated HTML. GitHub Pages deploys from `main` at `/(root)` after the push. The schedule is available from both the homepage and `/schedule/`. The assignment and resource URLs from the Spring 2024 site are retained.

## Switch the custom domain

1. Verify the Spring 2027 site at its staging address.
2. In [the Spring 2024 repository’s Pages settings](https://github.com/guoqi1123/ml1-s2024/settings/pages), remove the custom domain `ml1.qiguo.org`.
3. In [the Spring 2027 repository’s Pages settings](https://github.com/guoqi1123/ml1-s2027/settings/pages), add `ml1.qiguo.org` and wait for GitHub to check DNS. The existing DNS CNAME points to `guoqi1123.github.io`.
4. Once the certificate is ready, enable **Enforce HTTPS** and check the site and its links. [GitHub Pages custom-domain instructions](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)
