"""Themes API endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.theme import Theme
from app.models.article import Article
from app.schemas.theme import ThemeCreate, ThemeUpdate, ThemeResponse
from app.schemas.article import ArticleResponse, ArticleListResponse

router = APIRouter(prefix="/api/themes", tags=["themes"])


@router.get("", response_model=list[ThemeResponse])
async def get_themes(db: AsyncSession = Depends(get_db)):
    """List all themes."""
    result = await db.execute(select(Theme).order_by(Theme.name))
    themes = result.scalars().all()
    return [ThemeResponse.model_validate(t) for t in themes]


@router.post("", response_model=ThemeResponse, status_code=201)
async def create_theme(theme: ThemeCreate, db: AsyncSession = Depends(get_db)):
    """Create a new theme."""
    # Check for duplicate name
    result = await db.execute(select(Theme).where(Theme.name == theme.name))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=409, detail=f"Theme '{theme.name}' already exists")

    new_theme = Theme(name=theme.name, keywords=theme.keywords)
    db.add(new_theme)
    await db.commit()
    await db.refresh(new_theme)
    return ThemeResponse.model_validate(new_theme)


@router.put("/{theme_id}", response_model=ThemeResponse)
async def update_theme(
    theme_id: UUID, update: ThemeUpdate, db: AsyncSession = Depends(get_db)
):
    """Update a theme's keywords or settings."""
    result = await db.execute(select(Theme).where(Theme.id == theme_id))
    theme = result.scalar_one_or_none()
    if not theme:
        raise HTTPException(status_code=404, detail="Theme not found")

    if update.name is not None:
        theme.name = update.name
    if update.keywords is not None:
        theme.keywords = update.keywords
    if update.is_active is not None:
        theme.is_active = update.is_active

    await db.commit()
    await db.refresh(theme)
    return ThemeResponse.model_validate(theme)


@router.delete("/{theme_id}", status_code=204)
async def delete_theme(theme_id: UUID, db: AsyncSession = Depends(get_db)):
    """Delete a theme."""
    result = await db.execute(select(Theme).where(Theme.id == theme_id))
    theme = result.scalar_one_or_none()
    if not theme:
        raise HTTPException(status_code=404, detail="Theme not found")

    await db.delete(theme)
    await db.commit()


@router.get("/{theme_id}/news", response_model=ArticleListResponse)
async def get_theme_news(
    theme_id: UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Get news articles matching a theme."""
    result = await db.execute(select(Theme).where(Theme.id == theme_id))
    theme = result.scalar_one_or_none()
    if not theme:
        raise HTTPException(status_code=404, detail="Theme not found")

    query = (
        select(Article)
        .where(Article.themes.any(theme.name))
        .order_by(desc(Article.published_at))
    )

    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()

    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    result = await db.execute(query)
    articles = result.scalars().all()

    return ArticleListResponse(
        articles=[ArticleResponse.model_validate(a) for a in articles],
        total=total,
        page=page,
        page_size=page_size,
    )
