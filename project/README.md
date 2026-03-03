# FastAPI GraphQL Social Media API

A modern GraphQL API built with FastAPI, Graphene 3.0, and SQLAlchemy.

## Features
- **FastAPI**: High-performance asynchronous web framework.
- **Graphene 3.0**: Fully compatible with latest GraphQL specifications.
- **SQLite**: Local database support with SQLAlchemy ORM.
- **GraphiQL**: Interactive in-browser IDE.

## Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Seed the Database** (Optional but recommended):
   ```bash
   python seed.py
   ```

3. **Run the Application**:
   ```bash
   python app.py
   ```
   The server will start at `http://127.0.0.1:8002`.

## Using the API

Open your browser and navigate to `http://127.0.0.1:8002/graphql`.

### Sample Queries

#### 1. Fetch User (with variables)
**Query:**
```graphql
query GetUser($username: String!) {
  user(username: $username) {
    id
    username
    bio
    followersCount
    followingCount
    posts {
      id
      content
      likesCount
    }
  }
}
```
**Variables:**
```json
{ "username": "alice" }
```

#### 2. Create a Post
```graphql
mutation CreatePost($userId: Int!, $content: String!) {
  createPost(userId: $userId, content: $content) {
    post {
      id
      content
    }
  }
}
```

#### 3. Like a Post
```graphql
mutation LikePost($userId: Int!, $postId: Int!) {
  likePost(userId: $userId, postId: $postId) {
    likesCount
  }
}
```

## Project Structure
- `app.py`: FastAPI application and GraphQL handler.
- `schema.py`: Graphene types, queries, and mutations.
- `models.py`: SQLAlchemy database models.
- `database.py`: Database engine and session configuration.
- `seed.py`: Utility to populate initial data.
