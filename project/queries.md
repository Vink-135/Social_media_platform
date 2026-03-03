# 🚀 7 Perfect Queries

These are the most useful operations for this API. Copy and paste them into [GraphiQL](http://127.0.0.1:8002/graphql).

---

### 1️⃣ Full Profile (Alice)
Get everything: bio, stats, posts, and even nested comments.
```graphql
query AliceFullProfile {
  user(username: "alice") {
    username
    bio
    followersCount
    followingCount
    posts {
      content
      likesCount
      commentsCount
      comments {
        content
        author { username }
      }
    }
  }
}
```

### 2️⃣ Discover & Global Stats
See every user and every post on the platform in one go.
```graphql
query DiscoverGlobe {
  allUsers { username bio followersCount }
  allPosts { content author { username } }
}
```

### 3️⃣ Home Feed (Bob's POV)
See posts from the people you follow (Alice).
```graphql
query BobHomeFeed {
  feed(userId: 2) {
    content
    likesCount
    commentsCount
    author { username }
  }
}
```

### 4️⃣ Public Interaction (Add Comment)
Post a public comment on Alice's first post.
```graphql
mutation PostAComment {
  createComment(userId: 2, postId: 1, content: "This API is getting really good!") {
    comment { id content }
  }
}
```

### 5️⃣ Private Messaging (Send)
Send a direct message from Alice to Bob.
```graphql
mutation SendDirectMessage {
  sendMessage(fromUserId: 1, toUserId: 2, content: "Hey Bob! Check out the new messaging feature.") {
    message { content sentAt }
  }
}
```

### 6️⃣ Check Inbox
View messages received by or sent to a user.
```graphql
query CheckInbox {
  messages(userId: 2) {
    content
    fromUser { username }
    sentAt
  }
}
```

### 7️⃣ Social Signal (Like & Verify)
Like a post and immediately verify the like count update.
```graphql
mutation LikeAndVerify {
  likePost(userId: 1, postId: 2) {
    likesCount
  }
}
```

---

> [!TIP]
> **Why these work:** These use "Direct Style" (hardcoded IDs) so you don't need the Variables pane. Perfect for rapid testing!
