from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.database import get_db
from app.deps import get_current_user
from app.models import User, Post, Like, Comment, Follow, Bookmark
from app.schemas import PostOut

router = APIRouter(prefix="/api/posts", tags=["Posts"])
BASE_DIR = Path(__file__).resolve().parents[2]
POST_DIR = BASE_DIR / "uploads" / "posts"
ALLOWED={"image/jpeg":".jpg","image/png":".png","image/webp":".webp","image/gif":".gif"}

def serialize(post, db, current_id):
    return PostOut(id=post.id, caption=post.caption, image=post.image, created_at=post.created_at, user_id=post.user_id, username=post.author.username, profile_image=post.author.profile_image, likes_count=db.query(Like).filter(Like.post_id==post.id).count(), comments_count=db.query(Comment).filter(Comment.post_id==post.id).count(), liked_by_me=db.query(Like).filter(Like.post_id==post.id, Like.user_id==current_id).first() is not None, bookmarked_by_me=db.query(Bookmark).filter(Bookmark.post_id==post.id, Bookmark.user_id==current_id).first() is not None)

@router.post("", response_model=PostOut, status_code=201)
def create_post(caption: str = Form(""), image: UploadFile | None = File(None), db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    image_url=None
    if image and image.filename:
        if image.content_type not in ALLOWED: raise HTTPException(400,"Unsupported image type")
        data=image.file.read()
        if len(data)>10*1024*1024: raise HTTPException(400,"Image must be under 10 MB")
        POST_DIR.mkdir(parents=True,exist_ok=True); name=f"{uuid4().hex}{ALLOWED[image.content_type]}"; (POST_DIR/name).write_bytes(data); image_url=f"/uploads/posts/{name}"
    if not caption.strip() and not image_url: raise HTTPException(400,"Add a caption or image")
    post=Post(user_id=current.id, caption=caption.strip(), image=image_url); db.add(post); db.commit(); db.refresh(post); return serialize(post,db,current.id)

@router.get("", response_model=list[PostOut])
def all_posts(skip:int=0, limit:int=30, db:Session=Depends(get_db), current:User=Depends(get_current_user)):
    posts=db.query(Post).order_by(Post.created_at.desc()).offset(skip).limit(min(limit,100)).all(); return [serialize(p,db,current.id) for p in posts]

@router.get("/feed", response_model=list[PostOut])
def feed(db:Session=Depends(get_db), current:User=Depends(get_current_user)):
    ids=[x[0] for x in db.query(Follow.following_id).filter(Follow.follower_id==current.id).all()]+[current.id]
    posts=db.query(Post).filter(Post.user_id.in_(ids)).order_by(Post.created_at.desc()).limit(50).all(); return [serialize(p,db,current.id) for p in posts]

@router.get("/bookmarks", response_model=list[PostOut])
def bookmarked_posts(db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    posts = (
        db.query(Post)
        .join(Bookmark, Bookmark.post_id == Post.id)
        .filter(Bookmark.user_id == current.id)
        .order_by(Post.created_at.desc())
        .all()
    )
    return [serialize(post, db, current.id) for post in posts]


@router.get("/user/{user_id}", response_model=list[PostOut])
def user_posts(user_id:int, db:Session=Depends(get_db), current:User=Depends(get_current_user)):
    return [serialize(p,db,current.id) for p in db.query(Post).filter(Post.user_id==user_id).order_by(Post.created_at.desc()).all()]

@router.delete("/{post_id}")
def delete_post(post_id:int, db:Session=Depends(get_db), current:User=Depends(get_current_user)):
    post=db.get(Post,post_id)
    if not post: raise HTTPException(404,"Post not found")
    if post.user_id!=current.id: raise HTTPException(403,"Not allowed")
    db.delete(post); db.commit(); return {"message":"Post deleted"}
