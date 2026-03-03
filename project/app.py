from fastapi import FastAPI, Request, Response
from fastapi.responses import HTMLResponse
from database import Base, engine, SessionLocal
from schema import schema
import uvicorn
import json

app = FastAPI(title="GraphQL Social API")

# Create tables
Base.metadata.create_all(engine)

# GraphiQL HTML template (Fixed for Graphene 3 compatibility)
GRAPHIQL_HTML = """
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8" />
  <title>GraphiQL Social API</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/graphiql/graphiql.min.css" />
  <style>
    body { height: 100vh; margin: 0; overflow: hidden; font-family: sans-serif; }
    #graphiql { height: 100vh; }
  </style>
</head>
<body>
  <div id="graphiql">Loading...</div>
  <script src="https://cdn.jsdelivr.net/npm/react/umd/react.production.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/react-dom/umd/react-dom.production.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/graphiql/graphiql.min.js"></script>
  <script>
    const fetcher = (graphQLParams) => {
      return fetch('/graphql', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(graphQLParams),
      }).then(response => response.json());
    };
    
    // Pre-load a helpful query
    const defaultQuery = `query GetAlice {\\n  user(username: "alice") {\\n    id\\n    username\\n    bio\\n    followersCount\\n    posts {\\n      content\\n      likesCount\\n    }\\n  }\\n}`;

    ReactDOM.render(
      React.createElement(GraphiQL, { 
        fetcher: fetcher,
        query: defaultQuery,
        headerEditorEnabled: true,
        shouldPersistHeaders: true
      }),
      document.getElementById('graphiql'),
    );
  </script>
</body>
</html>
"""

@app.get("/graphql", response_class=HTMLResponse)
async def get_graphiql():
    return HTMLResponse(content=GRAPHIQL_HTML)

@app.post("/graphql")
async def graphql_handler(request: Request):
    try:
        data = await request.json()
    except Exception:
        return Response(content="Invalid JSON", status_code=400)
        
    query = data.get("query")
    variables = data.get("variables")
    operation_name = data.get("operationName")
    
    db = SessionLocal()
    try:
        result = schema.execute(
            query,
            variable_values=variables,
            operation_name=operation_name,
            context_value={"db": db}
        )
        
        response_data = {"data": result.data}
        if result.errors:
            response_data["errors"] = [{"message": str(err)} for err in result.errors]
            
        return response_data
    except Exception as e:
        return {"errors": [{"message": str(e)}]}
    finally:
        db.close()

@app.get("/")
async def root():
    return {"message": "GraphQL Social API is running. Go to /graphql for the interface."}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8002)