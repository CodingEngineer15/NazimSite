from flask import Flask, render_template, request, abort
import os, json
from rapidfuzz import process,fuzz

app = Flask(__name__)

# ---------------------------
# Load Posts from JSON Files
# ---------------------------

class Post:
    def __init__(self, slug, title, date, tags, content, index):
        self.slug = slug
        self.title = title
        self.date = date
        self.tags = tags
        self.content = content
        self.index = index

POSTS = []

def load_posts():
    files = sorted(os.listdir("posts"))
    for idx, filename in enumerate(files):
        if filename.endswith(".json"):
            with open(f"posts/{filename}", encoding="utf-8") as f:
                data = json.load(f)

            post = Post(
                slug=data["slug"],
                title=data["title"],
                date=data.get("date", ""),
                tags=data.get("tags", []),
                content=data.get("content", ""),
                index=idx
            )

            POSTS.append(post)

load_posts()
# ---------------------------
# Search corpora
# ---------------------------

# Focused (title + slug + tags)
TITLE_CORPUS = {
    f"{p.title} {p.slug} {' '.join(p.tags)}": p.slug
    for p in POSTS
}

# Full (includes content)
FULL_CORPUS = {
    f"{p.title} {p.slug} {' '.join(p.tags)} {p.content}": p.slug
    for p in POSTS
}
# Search corpus: maps text → slug
# Combines title, tags, and content for fuzzy search
SEARCH_CORPUS = {
    f"{p.title} {' '.join(p.tags)} {p.content}": p.slug
    for p in POSTS
}


# ---------------------------
# Routes
# ---------------------------

@app.route("/")
def index():
    return render_template("index.html", posts=POSTS)


@app.route("/post/<slug>")
def post(slug):
    post = next((p for p in POSTS if p.slug == slug), None)
    if not post:
        abort(404)

    prev_post = POSTS[post.index - 1] if post.index > 0 else None
    next_post = POSTS[post.index + 1] if post.index < len(POSTS) - 1 else None

    return render_template("post.html",
                           post=post,
                           prev_post=prev_post,
                           next_post=next_post)


@app.route("/search")
def search():
    query = request.args.get("q", "")
    mode = request.args.get("mode", "basic")  # default = basic

    if not query:
        return render_template("search.html", query="", results=[], mode=mode)

    # Choose corpus
    if mode == "advanced":
        corpus = FULL_CORPUS
        scorer = fuzz.partial_ratio  # better for long text
        cutoff = 40
    else:
        corpus = TITLE_CORPUS
        scorer = fuzz.WRatio  # better for short structured text
        cutoff = 60  # stricter for better relevance

    matches = process.extract(
        query,
        corpus.keys(),
        scorer=scorer,
        limit=20,
        score_cutoff=cutoff
    )

    results = []
    for text, score, _ in matches:
        slug = corpus[text]
        post = next((p for p in POSTS if p.slug == slug), None)
        if post:
            results.append({
                "slug": post.slug,
                "title": post.title,
                "date": post.date,
                "score": score
            })

    return render_template(
        "search.html",
        query=query,
        results=results,
        mode=mode
    )


if __name__ == "__main__":
    app.run(debug=False,host="0.0.0.0")

