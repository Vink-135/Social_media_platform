import graphene
from graphene import ObjectType, String, Int, Field, List
from database import SessionLocal
from models import User, Post, Comment, Follow, Like
from datetime import datetime


# ---------- TYPES ----------

class UserType(graphene.ObjectType):
    id = graphene.Int()
    username = graphene.String()
    bio = graphene.String()
    posts = graphene.List(lambda: PostType)
    followers_count = graphene.Int(name="followersCount")
    following_count = graphene.Int(name="followingCount")

    def resolve_posts(root, info):
        db = info.context.get("db")
        return db.query(Post).filter_by(user_id=root.id).all()

    def resolve_followers_count(root, info):
        db = info.context.get("db")
        return db.query(Follow).filter_by(following_id=root.id).count()

    def resolve_following_count(root, info):
        db = info.context.get("db")
        return db.query(Follow).filter_by(follower_id=root.id).count()


class CommentType(graphene.ObjectType):
    id = graphene.Int()
    content = graphene.String()
    author = graphene.Field(UserType)

    def resolve_author(root, info):
        db = info.context.get("db")
        return db.query(User).filter_by(id=root.user_id).first()


class MessageType(graphene.ObjectType):
    id = graphene.Int()
    content = graphene.String()
    from_user = graphene.Field(UserType, name="fromUser")
    to_user = graphene.Field(UserType, name="toUser")
    sent_at = graphene.String(name="sentAt")

    def resolve_from_user(root, info):
        db = info.context.get("db")
        return db.query(User).filter_by(id=root.sender_id).first()

    def resolve_to_user(root, info):
        db = info.context.get("db")
        return db.query(User).filter_by(id=root.receiver_id).first()

    def resolve_sent_at(root, info):
        return root.sent_at.isoformat()


class PostType(graphene.ObjectType):
    id = graphene.Int()
    content = graphene.String()
    image_url = graphene.String(name="imageUrl")
    likes_count = graphene.Int(name="likesCount")
    comments_count = graphene.Int(name="commentsCount")
    comments = graphene.List(CommentType)
    author = graphene.Field(UserType)

    def resolve_comments(root, info):
        db = info.context.get("db")
        return db.query(Comment).filter_by(post_id=root.id).all()

    def resolve_comments_count(root, info):
        db = info.context.get("db")
        return db.query(Comment).filter_by(post_id=root.id).count()

    def resolve_author(root, info):
        db = info.context.get("db")
        return db.query(User).filter_by(id=root.user_id).first()


# ---------- QUERIES ----------

class Query(graphene.ObjectType):
    user = graphene.Field(UserType, username=graphene.String())
    feed = graphene.List(PostType, userId=graphene.Int(name="userId"))
    followers = graphene.List(UserType, userId=graphene.Int(name="userId"))
    messages = graphene.List(MessageType, userId=graphene.Int(name="userId"))
    all_users = graphene.List(UserType, name="allUsers")
    all_posts = graphene.List(PostType, name="allPosts")

    def resolve_user(root, info, username=None):
        db = info.context.get("db")
        if username:
            return db.query(User).filter_by(username=username).first()
        return None

    def resolve_feed(root, info, userId):
        db = info.context.get("db")
        following = db.query(Follow).filter_by(follower_id=userId).all()
        ids = [f.following_id for f in following]
        return db.query(Post).filter(Post.user_id.in_(ids)).all()

    def resolve_followers(root, info, userId):
        db = info.context.get("db")
        followers = db.query(Follow).filter_by(following_id=userId).all()
        ids = [f.follower_id for f in followers]
        return db.query(User).filter(User.id.in_(ids)).all()

    def resolve_messages(root, info, userId):
        db = info.context.get("db")
        from models import Message  # Import here if needed to avoid circular issues, although it should be fine at top
        return db.query(Message).filter((Message.sender_id == userId) | (Message.receiver_id == userId)).all()

    def resolve_all_users(root, info):
        db = info.context.get("db")
        return db.query(User).all()

    def resolve_all_posts(root, info):
        db = info.context.get("db")
        return db.query(Post).all()


# ---------- MUTATIONS ----------

class CreatePost(graphene.Mutation):
    class Arguments:
        user_id = graphene.Int(name="userId")
        content = graphene.String()
        image_url = graphene.String(name="imageUrl")

    post = graphene.Field(PostType)

    def mutate(root, info, user_id, content, image_url=None):
        db = info.context.get("db")
        post = Post(user_id=user_id, content=content, image_url=image_url)
        db.add(post)
        db.commit()
        db.refresh(post)
        return CreatePost(post=post)


class CreateComment(graphene.Mutation):
    class Arguments:
        userId = graphene.Int(name="userId")
        postId = graphene.Int(name="postId")
        content = graphene.String()

    comment = graphene.Field(CommentType)

    def mutate(root, info, userId, postId, content):
        db = info.context.get("db")
        comment = Comment(user_id=userId, post_id=postId, content=content)
        db.add(comment)
        db.commit()
        db.refresh(comment)
        return CreateComment(comment=comment)


class SendMessage(graphene.Mutation):
    class Arguments:
        fromUserId = graphene.Int(name="fromUserId")
        toUserId = graphene.Int(name="toUserId")
        content = graphene.String()

    message = graphene.Field(MessageType)

    def mutate(root, info, fromUserId, toUserId, content):
        db = info.context.get("db")
        from models import Message
        msg = Message(sender_id=fromUserId, receiver_id=toUserId, content=content)
        db.add(msg)
        db.commit()
        db.refresh(msg)
        return SendMessage(message=msg)


class LikePost(graphene.Mutation):
    class Arguments:
        user_id = graphene.Int(name="userId")
        post_id = graphene.Int(name="postId")

    likes_count = graphene.Int(name="likesCount")

    def mutate(root, info, user_id, post_id):
        db = info.context.get("db")
        existing_like = db.query(Like).filter_by(user_id=user_id, post_id=post_id).first()
        if not existing_like:
            like = Like(user_id=user_id, post_id=post_id)
            db.add(like)
            db.commit()

        post = db.query(Post).filter_by(id=post_id).first()
        if post:
            count = db.query(Like).filter_by(post_id=post_id).count()
            post.likes_count = count
            db.commit()
            return LikePost(likes_count=post.likes_count)
        return LikePost(likes_count=0)


class Mutation(graphene.ObjectType):
    create_post = CreatePost.Field()
    create_comment = CreateComment.Field()
    send_message = SendMessage.Field()
    like_post = LikePost.Field()


schema = graphene.Schema(query=Query, mutation=Mutation)


