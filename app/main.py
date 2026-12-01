from pathlib import Path
from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from app.database import Base, engine, get_db
from app.models import ClickEvent, Link
from app.schemas import LinkCreate, LinkResponse, LinkStatsResponse
from app.services import build_link_stats, generate_short_code

Base.metadata.create_all(bind=engine)

BASE_DIR = Path(__file__).resolve().parent
INDEX_TEMPLATE = BASE_DIR / "templates" / "index.html"
RESERVED_CODES = {"health", "docs", "redoc", "openapi.json", "api"}

app = FastAPI(
    title="URL Shortener + Analytics",
    version="0.1.0",
    description="API de encurtamento de URLs com rastreamento de cliques e métricas.",
)


@app.get("/", response_class=HTMLResponse)
def home_page():
    return HTMLResponse(content=INDEX_TEMPLATE.read_text(encoding="utf-8"))


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/links", response_model=LinkResponse, status_code=status.HTTP_201_CREATED)
def create_short_link(payload: LinkCreate, db: Session = Depends(get_db)):
    if payload.custom_code:
        code = payload.custom_code.strip()
        if code.lower() in RESERVED_CODES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Esse código é reservado pelo sistema.",
            )
        existing = db.query(Link).filter(Link.code == code).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Esse código personalizado já está em uso.",
            )
    else:
        code = generate_short_code(db)

    new_link = Link(
        code=code,
        original_url=payload.original_url,
    )
    db.add(new_link)
    db.commit()
    db.refresh(new_link)
    return new_link


@app.get("/api/links", response_model=list[LinkResponse])
def list_links(db: Session = Depends(get_db)):
    return db.query(Link).order_by(Link.created_at.desc()).all()


@app.get("/api/links/{code}/stats", response_model=LinkStatsResponse)
def get_link_stats(code: str, db: Session = Depends(get_db)):
    link = db.query(Link).filter(Link.code == code).first()
    if not link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Link curto não encontrado.",
        )
    return build_link_stats(link)


@app.get("/{code}")
def redirect_to_original(
    code: str,
    request: Request,
    referer: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    link = db.query(Link).filter(Link.code == code).first()
    if not link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Link curto não encontrado.",
        )

    user_agent = request.headers.get("user-agent")
    event = ClickEvent(
        link_id=link.id,
        user_agent=user_agent,
        referrer=referer,
    )
    link.total_clicks += 1

    db.add(event)
    db.commit()

    return RedirectResponse(url=link.original_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)