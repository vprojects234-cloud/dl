"""
setup_model.py

Run this ONCE, while this laptop still has internet access, before it goes
into the factory / offline network:

    python setup_model.py

It downloads and caches the small semantic-search model (~90MB) that
app.py needs for real semantic search. After this has been run
successfully one time, the model is saved on this laptop and app.py will
never need the internet again.

If you skip this step, the library app still works — it just falls back
to plain keyword search instead of semantic search — see app.py.
"""
from sentence_transformers import SentenceTransformer

print("Downloading the semantic search model (about 90MB)...")
print("This only happens once. Please wait...")

model = SentenceTransformer("all-MiniLM-L6-v2")

print()
print("Done! The model is now saved on this laptop.")
print("You can run this app fully offline from now on.")
