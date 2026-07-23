"""
Digital Library — CFA

A single-page web app: upload books, see the list, and search them.

Semantic search vs. keyword search — how this app decides which to use:
  1. It tries to load the small semantic search model (downloaded once by
     setup_model.py). If that model is present on this laptop, search
     understands MEANING, not just matching words.
  2. If the model isn't there yet (you haven't run setup_model.py, or this
     is the very first run before you've had internet), it automatically
     falls back to keyword search (TF-IDF) instead of crashing.

Either way, the app works. Run setup_model.py once to get the better
version of search.
"""
import os
import json
import sqlite3
from flask import Flask, render_template, request, redirect, send_from_directory

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

try:
    import fitz  # PyMuPDF — used for OCR fallback and page rendering
    HAS_FITZ = True
except ImportError:
    HAS_FITZ = False

try:
    import pytesseract
    from PIL import Image
    HAS_OCR = True
except ImportError:
    HAS_OCR = False

try:
    import docx  # python-docx, for .docx Word files
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

from translate_free import translate_text as translate_text_free, LANGUAGES as FREE_LANGUAGES

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
DB_FILE = "library.db"

# ---------- try to load the semantic model, fall back cleanly if missing ----------
SEMANTIC_MODEL = None
try:
    from sentence_transformers import SentenceTransformer, util as st_util
    SEMANTIC_MODEL = SentenceTransformer("all-MiniLM-L6-v2", local_files_only=True)
    print("[library] Semantic search model found — using real semantic search.")
except Exception:
    print("[library] Semantic search model not found — using keyword search instead.")
    print("[library] Run 'python setup_model.py' once (with internet) to enable semantic search.")


# ================= DATABASE =================

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            filename TEXT NOT NULL,
            text_content TEXT,
            embedding TEXT
        )
    """)
    conn.commit()
    conn.close()


# ================= TEXT / EMBEDDING HELPERS =================

def _extract_pdf_text_direct(filepath):
    try:
        reader = PdfReader(filepath)
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    except Exception:
        return ""


def _extract_pdf_text_ocr(filepath, max_pages=15):
    """Last resort for scanned/photographed PDFs with no real text layer."""
    if not HAS_FITZ or not HAS_OCR:
        return ""
    try:
        doc = fitz.open(filepath)
        parts = []
        for i, page in enumerate(doc):
            if i >= max_pages:
                break
            pix = page.get_pixmap(dpi=200)
            tmp_path = f"/tmp/_ocr_{os.getpid()}_{i}.png"
            pix.save(tmp_path)
            try:
                parts.append(pytesseract.image_to_string(Image.open(tmp_path)))
            finally:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
        return "\n".join(parts)
    except Exception:
        return ""


def _extract_docx_text(filepath):
    if not HAS_DOCX:
        return ""
    try:
        d = docx.Document(filepath)
        return "\n".join(p.text for p in d.paragraphs)
    except Exception:
        return ""


def _extract_image_text(filepath):
    """A photo/scan of a page uploaded directly as an image file (not inside a PDF)."""
    if not HAS_OCR:
        return ""
    try:
        return pytesseract.image_to_string(Image.open(filepath))
    except Exception:
        return ""


def extract_text(filepath):
    ext = os.path.splitext(filepath)[1].lower()

    if ext in (".txt", ".md"):
        with open(filepath, "r", errors="ignore") as f:
            return f.read()

    if ext == ".docx":
        return _extract_docx_text(filepath)

    if ext in (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp"):
        return _extract_image_text(filepath)

    if ext == ".pdf":
        text = _extract_pdf_text_direct(filepath)
        if len(text.strip()) < 40:
            text = _extract_pdf_text_ocr(filepath)  # falls back for scanned PDFs
        return text

    return ""  # unsupported format


def compute_embedding(text):
    """Returns a JSON string of the embedding vector, or None if no model is loaded."""
    if SEMANTIC_MODEL is None or not text.strip():
        return None
    vector = SEMANTIC_MODEL.encode(text[:5000])  # cap length for speed
    return json.dumps(vector.tolist())


def semantic_search(query, books):
    """books: list of sqlite Row objects that all have a non-null embedding."""
    query_vector = SEMANTIC_MODEL.encode(query)
    results = []
    for book in books:
        book_vector = json.loads(book["embedding"])
        score = float(st_util.cos_sim(query_vector, book_vector)[0][0])
        results.append({"id": book["id"], "title": book["title"], "filename": book["filename"], "score": round(score, 3)})
    results.sort(key=lambda r: r["score"], reverse=True)
    return results


def keyword_search(query, books):
    """Fallback: plain TF-IDF keyword search, used if the semantic model isn't installed."""
    documents = [b["text_content"] or "" for b in books]
    if not any(documents):
        return []
    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform(documents + [query])
    scores = cosine_similarity(matrix[-1], matrix[:-1]).flatten()
    results = [{"id": b["id"], "title": b["title"], "filename": b["filename"], "score": round(float(s), 3)} for b, s in zip(books, scores)]
    results.sort(key=lambda r: r["score"], reverse=True)
    return results


# ================= ROUTES =================

@app.route("/view/<filename>")
def view_book(filename):
    """
    Serves the actual uploaded file. PDFs, images, and text files render
    directly in the browser tab this way - no download happens.
    Word docs (.docx) can't be displayed this way; browsers have no
    built-in Word viewer (this is a browser limitation, not something
    fixable from the server side) - use /read/<id> for those instead.
    """
    return send_from_directory(UPLOAD_FOLDER, filename)


@app.route("/read/<int:book_id>")
def read_book(book_id):
    """
    Shows the extracted text of any book directly on the page - works for
    every supported format, including Word docs, with no download at all.
    If a target language is given, translates it via Google Translate first.
    """
    conn = get_db()
    book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    conn.close()
    if book is None:
        return "Book not found.", 404

    target_lang = request.args.get("lang", "")
    translated_text = None
    translate_error = None
    if target_lang:
        translated_text, translate_error = translate_text_free(book["text_content"], target_lang)

    return render_template("read.html", book=book, languages=FREE_LANGUAGES,
                            current_lang=target_lang, translated_text=translated_text,
                            translate_error=translate_error)


@app.route("/")
def home():
    conn = get_db()
    books = conn.execute("SELECT * FROM books ORDER BY id DESC").fetchall()
    conn.close()
    notice = request.args.get("notice")
    return render_template("index.html", books=books, results=None, query="",
                            semantic_enabled=(SEMANTIC_MODEL is not None), notice=notice)


SUPPORTED_EXTENSIONS = (".pdf", ".docx", ".txt", ".md", ".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp")


@app.route("/upload", methods=["POST"])
def upload():
    file = request.files["book_file"]
    title = request.form.get("title") or file.filename
    ext = os.path.splitext(file.filename)[1].lower()

    if ext not in SUPPORTED_EXTENSIONS:
        conn = get_db()
        books = conn.execute("SELECT * FROM books ORDER BY id DESC").fetchall()
        conn.close()
        notice = f"'{ext or 'that file type'}' isn't supported yet. Supported: PDF, Word (.docx), text, and image scans."
        return render_template("index.html", books=books, results=None, query="",
                                semantic_enabled=(SEMANTIC_MODEL is not None), notice=notice)

    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)

    text = extract_text(filepath)
    embedding = compute_embedding(text)

    conn = get_db()
    conn.execute(
        "INSERT INTO books (title, filename, text_content, embedding) VALUES (?, ?, ?, ?)",
        (title, file.filename, text, embedding),
    )
    conn.commit()
    conn.close()

    notice = None
    if not text.strip():
        notice = f"'{file.filename}' was uploaded, but no readable text was found in it (it may be blank or a low-quality scan)."
    return redirect("/" if not notice else f"/?notice={notice}")


@app.route("/search")
def search():
    query = request.args.get("q", "").strip()
    conn = get_db()
    all_books = conn.execute("SELECT * FROM books").fetchall()
    conn.close()

    results = []
    if query and all_books:
        if SEMANTIC_MODEL is not None:
            usable = [b for b in all_books if b["embedding"]]
            results = semantic_search(query, usable)
        else:
            results = keyword_search(query, all_books)
        results = [r for r in results if r["score"] > 0.05]

    conn2 = get_db()
    books = conn2.execute("SELECT * FROM books ORDER BY id DESC").fetchall()
    conn2.close()
    return render_template("index.html", books=books, results=results, query=query,
                            semantic_enabled=(SEMANTIC_MODEL is not None))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
