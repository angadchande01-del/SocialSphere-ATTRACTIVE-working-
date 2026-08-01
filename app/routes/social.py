from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.deps import get_current_user
from app.models import User, Post, Like, Comment, Follow, Bookmark
from app.schemas import CommentCreate, CommentOut

router=APIRouter(prefix="/api", tags=["Social"])

@router.post("/posts/{post_id}/like")
def toggle_like(post_id:int, db:Session=Depends(get_db), current:User=Depends(get_current_user)):
    if not db.get(Post,post_id): raise HTTPException(404,"Post not found")
    like=db.query(Like).filter(Like.post_id==post_id,Like.user_id==current.id).first()
    if like: db.delete(like); liked=False
    else: db.add(Like(post_id=post_id,user_id=current.id)); liked=True
    db.commit(); return {"liked":liked,"likes_count":db.query(Like).filter(Like.post_id==post_id).count()}

@router.post("/posts/{post_id}/bookmark")
def toggle_bookmark(post_id:int, db:Session=Depends(get_db), current:User=Depends(get_current_user)):
    if not db.get(Post,post_id): raise HTTPException(404,"Post not found")
    x=db.query(Bookmark).filter(Bookmark.post_id==post_id,Bookmark.user_id==current.id).first()
    if x: db.delete(x); saved=False
    else: db.add(Bookmark(post_id=post_id,user_id=current.id)); saved=True
    db.commit(); return {"bookmarked":saved}

@router.post("/posts/{post_id}/comments", response_model=CommentOut, status_code=201)
def add_comment(post_id:int,data:CommentCreate,db:Session=Depends(get_db),current:User=Depends(get_current_user)):
    if not db.get(Post,post_id): raise HTTPException(404,"Post not found")
    c=Comment(post_id=post_id,user_id=current.id,text=data.text.strip());db.add(c);db.commit();db.refresh(c)
    return CommentOut(id=c.id,text=c.text,created_at=c.created_at,user_id=current.id,username=current.username,profile_image=current.profile_image)

@router.get("/posts/{post_id}/comments",response_model=list[CommentOut])
def comments(post_id:int,db:Session=Depends(get_db),_:User=Depends(get_current_user)):
    rows=db.query(Comment).filter(Comment.post_id==post_id).order_by(Comment.created_at.asc()).all(); return [CommentOut(id=c.id,text=c.text,created_at=c.created_at,user_id=c.user_id,username=c.author.username,profile_image=c.author.profile_image) for c in rows]

@router.delete("/comments/{comment_id}")
def delete_comment(comment_id:int,db:Session=Depends(get_db),current:User=Depends(get_current_user)):
    c=db.get(Comment,comment_id)
    if not c: raise HTTPException(404,"Comment not found")
    if c.user_id!=current.id: raise HTTPException(403,"Not allowed")
    db.delete(c);db.commit();return {"message":"Comment deleted"}

@router.post("/users/{user_id}/follow")
def toggle_follow(user_id:int,db:Session=Depends(get_db),current:User=Depends(get_current_user)):
    if user_id==current.id: raise HTTPException(400,"You cannot follow yourself")
    if not db.get(User,user_id): raise HTTPException(404,"User not found")
    x=db.query(Follow).filter(Follow.follower_id==current.id,Follow.following_id==user_id).first()
    if x: db.delete(x); following=False
    else: db.add(Follow(follower_id=current.id,following_id=user_id)); following=True
    db.commit(); return {"following":following}
