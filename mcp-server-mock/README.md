# Mock LinkedIn MCP Server

This is a **mock/test server** that simulates LinkedIn API without requiring real LinkedIn authentication.

## Purpose

- ✅ **Test the entire system** without LinkedIn OAuth setup
- ✅ **No API keys required** (except for LLM)
- ✅ **See what would be posted** without actually posting
- ✅ **Faster development** and testing

## How It Works

This server implements the same MCP tools as the real LinkedIn server, but:

1. **Doesn't connect to LinkedIn** - All operations are simulated
2. **Stores posts in memory** - Posts are logged but not persisted
3. **Returns mock data** - Profile info and responses are simulated
4. **Provides visual feedback** - Console output shows what would happen

## Setup

```bash
# Install dependencies
npm install

# Run the server
node index.js

# Or use with the Python agent
# Set in your .env:
# MCP_SERVER_PATH=/path/to/this/index.js
```

## Available Tools

### `create_post`
Simulates creating a LinkedIn post.

**Input:**
- `text` (string, required): Post content
- `visibility` (string, optional): PUBLIC, CONNECTIONS, or LOGGED_IN

**Output:**
```json
{
  "success": true,
  "message": "Mock post created successfully",
  "post": {
    "id": "mock-post-1",
    "text": "Your post content",
    "visibility": "PUBLIC",
    "createdAt": "2025-01-30T...",
    "url": "https://www.linkedin.com/feed/update/mock-post-1"
  }
}
```

**Console Output:**
```
==========================================================
📝 MOCK POST CREATED
==========================================================
Post ID: mock-post-1
Visibility: PUBLIC
Created: 2025-01-30T...

Content (123 chars):
----------------------------------------------------------
Your post content here...
----------------------------------------------------------
Total mock posts in session: 1
==========================================================
```

### `get_profile`
Returns mock profile information.

**Output:**
```json
{
  "success": true,
  "profile": {
    "id": "mock-user-12345",
    "firstName": "Test",
    "lastName": "User",
    "headline": "Software Engineer | AI Enthusiast"
  }
}
```

### `list_posts`
Lists all mock posts created in the current session.

**Output:**
```json
{
  "success": true,
  "count": 3,
  "posts": [...]
}
```

## Testing the Server

### Direct Test
```bash
# Start the server
node index.js

# In another terminal, use the Python CLI
python cli.py test-mcp

# Create a mock post
python cli.py post "Test post from mock server!"
```

### With Python Agent
```python
from mcp_linkedin_client import LinkedInMCPClient

async def test():
    client = LinkedInMCPClient("/path/to/this/index.js")
    async with client:
        result = await client.create_post(
            content="Testing mock server!",
            visibility="PUBLIC"
        )
        print(result)
```

## What You'll See

When you create a post through the mock server:

1. **In your Python app**: Success response with mock data
2. **In server console**: Detailed post information and content
3. **No real LinkedIn post**: Nothing is actually posted

## Switching to Real LinkedIn

When ready for production:

1. Set up LinkedIn OAuth (see `LINKEDIN_TOKEN_SETUP.md`)
2. Get your access token
3. Switch to the real MCP server:
   ```bash
   # In .env
   MCP_SERVER_PATH=/path/to/mcp-server-example/index.js
   LINKEDIN_ACCESS_TOKEN=your_real_token
   ```

## Advantages

- **Fast iteration**: Test changes instantly
- **No rate limits**: Post as much as you want
- **Safe testing**: Can't accidentally spam LinkedIn
- **Offline development**: Work without internet
- **Clear feedback**: See exactly what would be posted

## Limitations

- Posts aren't actually created on LinkedIn
- No real engagement metrics
- Profile data is static/fake
- Posts are lost when server restarts

## Use Cases

- ✅ **Development**: Test new features
- ✅ **Content preview**: See generated posts before going live
- ✅ **CI/CD**: Automated testing
- ✅ **Demos**: Show the system without LinkedIn account
- ✅ **Learning**: Understand MCP protocol

## Example Session

```bash
$ node index.js
==================================================
LinkedIn MCP Mock Server
==================================================
Running in MOCK mode - no real LinkedIn posts will be made
All posts are simulated and stored in memory only
==================================================
✅ Mock LinkedIn MCP server running on stdio
Ready to receive requests...

[Creates post via Python app]

==========================================================
📝 MOCK POST CREATED
==========================================================
Post ID: mock-post-1
Visibility: PUBLIC
Created: 2025-01-30T10:30:00.000Z

Content (87 chars):
----------------------------------------------------------
Excited to share my thoughts on AI automation and 
the future of software development! 🚀
----------------------------------------------------------
Total mock posts in session: 1
==========================================================
```

## Tips

1. **Keep server running**: Leave it running during development
2. **Check console**: Server shows all activity
3. **Test thoroughly**: Use mock server before real LinkedIn
4. **Save good posts**: Copy content you want to post for real later

---

**Perfect for**: Testing, development, demos, and learning the system!
