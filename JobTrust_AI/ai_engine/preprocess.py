"""Text cleaning shared by training and prediction (must stay identical)."""
import re
from nltk.stem import PorterStemmer

_stem = PorterStemmer()
_URL = re.compile(r"https?://\S+|www\.\S+")
_TAG = re.compile(r"<[^>]+>")
_NON = re.compile(r"[^a-z0-9\s]")


def clean_text(text, stem=True):
    if text is None or (isinstance(text, float) and text != text):
        return ""
    t = _TAG.sub(" ", str(text).lower())
    t = _URL.sub(" urltoken ", t)
    t = _NON.sub(" ", t)
    words = t.split()
    if stem:
        words = [_stem.stem(w) for w in words]
    return " ".join(words)
