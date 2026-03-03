from database import SessionLocal, Base, engine
from models import User, Post, Comment, Follow
from datetime import datetime

# Reset database
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    # Create Users
    user1 = User(username="alice", email="alice@example.com", bio="I love GraphQL!", avatar_url="https://api.dicebear.com/7.x/avataaars/svg?seed=Alice")
    user2 = User(username="bob", email="bob@example.com", bio="Just a bob.", avatar_url="https://api.dicebear.com/7.x/avataaars/svg?seed=Bob")
    
    db.add(user1)
    db.add(user2)
    db.commit()
    db.refresh(user1)
    db.refresh(user2)

    # Create Posts
    post1 = Post(user_id=user1.id, content="First post ever! #hello", likes_count=10)
    post2 = Post(user_id=user2.id, content="GraphQL is indeed awesome.", likes_count=5)
    
    db.add(post1)
    db.add(post2)
    db.commit()
    db.refresh(post1)
    db.refresh(post2)

    # Create Comments
    comment1 = Comment(post_id=post1.id, user_id=user2.id, content="Nice post!")
    db.add(comment1)

    # Create Follows
    follow1 = Follow(follower_id=user2.id, following_id=user1.id)
    db.add(follow1)

    db.commit()
    print("Database seeded successfully!")

except Exception as e:
    print(f"Error seeding database: {e}")
    db.rollback()
finally:
    db.close()
