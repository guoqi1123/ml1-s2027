# ECE 50024 Machine Learning

Purdue University course website for Spring 2027. The source is plain HTML and CSS and deploys directly to GitHub Pages.

## Preview locally

Run from this directory.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [localhost:8000](http://localhost:8000/). Edit `index.html` for course content and `styles.css` for presentation. The HTML files in `assignments/`, `info/`, `policies/`, `resources/`, and `schedule/` keep links from the Spring 2024 site working.

## GitHub Pages

Under **Settings → Pages**, select **Deploy from a branch**, then select `main` and `/(root)`. The staging address is [guoqi1123.github.io/ml1-s2027](https://guoqi1123.github.io/ml1-s2027/).

## Switch the custom domain

1. Verify the Spring 2027 site at its staging address.
2. In [the Spring 2024 repository’s Pages settings](https://github.com/guoqi1123/ml1-s2024/settings/pages), remove the custom domain `ml1.qiguo.org`.
3. In [the Spring 2027 repository’s Pages settings](https://github.com/guoqi1123/ml1-s2027/settings/pages), add `ml1.qiguo.org` and wait for GitHub to check DNS. The existing DNS CNAME already points to `guoqi1123.github.io`.
4. Once the certificate is ready, enable **Enforce HTTPS** and check the site and its links. [GitHub Pages custom-domain instructions](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)

Add the syllabus, dated schedule, and assessment details once they’re finalized. Student submissions and grades belong in Brightspace.
