# Translation — Setup (there's barely any)

This app uses **MyMemory**, a free translation service. Unlike Google
Translate, there is genuinely nothing to sign up for:

- No account
- No card
- No API key
- No config needed at all

## The one tradeoff: a daily limit

Since it's free with no signup, there's a daily usage cap — about 5,000
words/day, shared across anyone using this same internet connection.
That resets every 24 hours automatically.

**Optional: raise the limit for free.** If you put a real email address
into `config.py`:
```python
MYMEMORY_EMAIL = "your.email@example.com"
```
your daily limit goes up to about 50,000 words/day — still completely
free, just a higher quota tied to that email. Totally optional; the app
works fine without it.

## Install the one extra package this needs

```
pip install requests
```

## Using it

1. Run the app, upload a book, click **Read**
2. Use the language dropdown at the top → pick a language
3. The page reloads with the translated text

If you ever see a message about the daily limit being reached, that's
real, not a bug — just wait until it resets, or add your email above.

## If you outgrow this or want zero internet dependency

Two alternatives exist if this ever isn't enough:
- **Argos Translate** — fully offline after a one-time model download,
  no daily limit at all, but noticeably lower quality for some languages
  (especially Tamil).
- The offline glossary-based translation from the earlier factory
  project — works with zero internet ever, but only translates
  pre-defined technical/safety terms, not full sentences.

Ask if you want either of those built in instead.
