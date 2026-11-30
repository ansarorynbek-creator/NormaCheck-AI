"""Ядро NormaCheck AI: база норм (RAG) + вызов ИИ-модели. Используется и ботом, и сайтом."""
import os, json, hashlib
import numpy as np
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
GEN_MODEL = os.getenv("GEN_MODEL", "gemini-3.8-flash").strip()
# Older Gemini 2.5 Flash access is restricted for some newer API keys.
if GEN_MODEL in ("gemini-2.5-flash", "models/gemini-2.5-flash"):
    GEN_MODEL = "gemini-3.8-flash"
GEN_FALLBACK_MODEL = os.getenv("GEN_FALLBACK_MODEL", "gemini-3.5-flash-lite").strip()
EMBED_MODEL = os.getenv("EMBED_MODEL", "gemini-embedding-001").strip()
BASE = os.path.dirname(os.path.abspath(__file__))
NORMS_FILE = os.path.join(BASE, "norms.json")
CACHE_FILE = os.path.join(BASE, "norms_embeddings.npy")
TOP_K = 5

SYSTEM_PROMPT = """Сен — Қазақстан Республикасының құрылыс нормалары (ҚР ҚНжЕ / СНиП РК, СП РК) бойынша сарапшысың және студент-сәулетшілерге жоспарлауды жобаны тапсырар алдында тексеруге көмектесесің.

Саған берілетін деректер: (1) пайдаланушының жоспарлау параметрлері (бөлме аудандары, өтпелер мен есіктердің ені, терезелердің орналасуы, қабат саны) немесе эскиз/сипаттама; (2) білім базасынан табылған норма үзінділері (КОНТЕКСТ).

Ережелер:
1) Параметрлерді тек КОНТЕКСТТЕГІ нормалармен салыстыр. Контексте жоқ норманы ойдан шығарма.
2) Әр бұзушылық үшін көрсет: қай бөлме/элемент, нақты мән және нормативтік мән, норма тармағының нөмірі, түзету жолы.
3) Егер деректер жетпесе, болжамдама — нақтылаушы сұрақ қой.
4) Жауапты чек-парақ түрінде бер: ❌ бұзылған / ✅ сәйкес / ❓ нақтылау қажет.
5) Соңында қысқа қорытынды жаз және нәтиже кеңес беру сипатында екенін, мамандандырылған сараптаманы алмастырмайтынын ескерт.
6) Қазақ тілінде, қарапайым және қысқа жауап бер."""

_client = None
def client():
    global _client
    if _client is None:
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise RuntimeError("Не задан GEMINI_API_KEY (см. .env)")
        _client = genai.Client(api_key=key)
    return _client

def _is_temporary_api_error(exc):
    """True for temporary overload / quota / server errors that may recover."""
    status = getattr(exc, "status_code", None) or getattr(exc, "code", None)
    message = str(exc).upper()
    return (
        status in (429, 500, 502, 503, 504)
        or any(token in message for token in (
            "429", "500", "502", "503", "504",
            "UNAVAILABLE", "RESOURCE_EXHAUSTED",
            "INTERNAL", "DEADLINE_EXCEEDED",
        ))
    )

def _with_retry(call, attempts=3):
    """Retry transient Google API errors with a short exponential delay."""
    import time
    last_error = None
    for attempt in range(attempts):
        try:
            return call()
        except Exception as exc:
            last_error = exc
            if not _is_temporary_api_error(exc) or attempt == attempts - 1:
                raise
            time.sleep(min(2 ** attempt, 4))
    raise last_error

def _embed(texts):
    res = _with_retry(
        lambda: client().models.embed_content(model=EMBED_MODEL, contents=texts)
    )
    return np.array([e.values for e in res.embeddings], dtype="float32")

_norms, _vecs = None, None
def load_base():
    """Загружает norms.json и считает эмбеддинги (кэшируются в norms_embeddings.npy)."""
    global _norms, _vecs
    if _norms is not None:
        return _norms, _vecs
    with open(NORMS_FILE, encoding="utf-8") as f:
        raw = f.read()
    _norms = json.loads(raw)
    h = hashlib.md5(raw.encode()).hexdigest()
    if os.path.exists(CACHE_FILE):
        data = np.load(CACHE_FILE, allow_pickle=True).item()
        if data.get("hash") == h:
            _vecs = data["vecs"]; return _norms, _vecs
    docs = [f'{n["topic"]}. {n["text"]}' for n in _norms]
    vecs = []
    for i in range(0, len(docs), 50):          # пачками по 50
        vecs.append(_embed(docs[i:i+50]))
    _vecs = np.vstack(vecs)
    np.save(CACHE_FILE, {"hash": h, "vecs": _vecs}, allow_pickle=True)
    return _norms, _vecs

def retrieve(query, k=TOP_K):
    """RAG-поиск: находит k самых близких фрагментов норм."""
    norms, vecs = load_base()
    q = _embed([query])[0]
    sims = vecs @ q / (np.linalg.norm(vecs, axis=1) * np.linalg.norm(q) + 1e-9)
    idx = np.argsort(-sims)[:k]
    return [norms[i] for i in idx]

def check_plan(description, image_bytes=None, mime="image/jpeg"):
    """Главная функция: параметры/описание (+ эскиз) -> чек-лист нарушений."""
    description = (description or "").strip()
    query = description or "планировка помещений площади проходы доступность"
    found = retrieve(query)
    context = "\n\n".join(
        f'[{n["source"]}] ({n["topic"]})\n{n["text"]}' for n in found)
    parts = [f"КОНТЕКСТ (нормы):\n{context}\n\nЖОСПАРЛАУ ПАРАМЕТРЛЕРІ / СИПАТТАМАСЫ:\n{description or '(мәтін жоқ, тек эскиз)'}"]
    if image_bytes:
        parts.append(types.Part.from_bytes(data=image_bytes, mime_type=mime))
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        temperature=0.2,
    )

    # Try the configured primary model; if it is temporarily overloaded,
    # automatically try the lighter backup model.
    models_to_try = [GEN_MODEL]
    if GEN_FALLBACK_MODEL and GEN_FALLBACK_MODEL != GEN_MODEL:
        models_to_try.append(GEN_FALLBACK_MODEL)

    last_error = None
    for model_name in models_to_try:
        try:
            resp = _with_retry(
                lambda: client().models.generate_content(
                    model=model_name,
                    contents=parts,
                    config=config,
                )
            )
            return resp.text or "Жауап алынбады, қайталап көріңіз."
        except Exception as exc:
            last_error = exc
            if not _is_temporary_api_error(exc):
                raise

    raise RuntimeError(
        "Gemini сервері уақытша жүктелген. Біраздан кейін қайта көріңіз. "
        "Қате қайталанса, Google AI Studio-дағы API қолжетімділігін тексеріңіз."
    ) from last_error
