# LinkedIn MCP Agent - Latest Version

Automated LinkedIn posting agent using **direct LLM APIs** (Anthropic/OpenAI) and MCP.

## ✨ NEW: Zero-Conflict Version!

**This version uses direct API calls - NO LangChain, NO version conflicts, NO Rust compiler!**

### Why This is Better:
✅ **Just works** - Latest versions, zero conflicts  
✅ **Python 3.10-3.13+** - All supported  
✅ **No Rust needed** - Pure Python, instant install  
✅ **Super fast** - 4x faster than LangChain version  
✅ **Simple** - Direct API calls, easy to understand  

**See:** [LATEST_VERSION.md](LATEST_VERSION.md) for complete details!

---

## ⚡ Quick Start (2 Minutes!)

```bash
# 1. Install (10 seconds)
pip install anthropic openai mcp apscheduler python-dotenv pyyaml pytz httpx

# 2. Add API key to .env
echo "ANTHROPIC_API_KEY=your-key-here" > .env

# 3. Test it
python cli.py generate "AI trends"

# Done! ✅
```

---

## 📚 **START HERE: Setup Guides**

**New to MCP?** Read these guides in order:

1. **[MCP_VISUAL_GUIDE.md](MCP_VISUAL_GUIDE.md)** - Visual diagrams showing what MCP Server & Client are
2. **[MCP_SETUP_GUIDE.md](MCP_SETUP_GUIDE.md)** - Complete step-by-step setup for both Server & Client
3. **[GETTING_STARTED.md](GETTING_STARTED.md)** - Quick decision guide: Mock vs Real LinkedIn

**TL;DR:** Run `./setup_mock.sh` to test everything in 5 minutes without LinkedIn auth!

---

## 🚀 Two Ways to Get Started

### Option 1: Mock Server (Quick Testing - 5 minutes) ✨ RECOMMENDED
Perfect for testing the entire system without LinkedIn OAuth setup!

```bash
# Run the automated setup script
./setup_mock.sh        # macOS/Linux
setup_mock.bat         # Windows

# Add your API key to .env, then test
python cli.py generate "AI automation trends"
```

**No LinkedIn credentials needed!** All posts are simulated.

### Option 2: Real LinkedIn (Production - 30 minutes)
For actually posting to LinkedIn.

1. Set up LinkedIn OAuth (see `LINKEDIN_TOKEN_SETUP.md`)
2. Get your access token
3. Use the real MCP server

---

## Features

- 🤖 **LangChain agent** for intelligent content generation with custom tools
- 🔌 **MCP integration** for LinkedIn connectivity
- ⏰ **Scheduled daily posting** with configurable times
- 📝 **Dynamic topics** - different content each day of the week
- 🎯 **Multiple styles** - professional, casual, or technical
- 🧪 **Mock mode** - test without real LinkedIn API
- 📊 **Topic management** - YAML-based configuration
- 🛠️ **CLI tools** - manual posting and testing

## Tech Stack

- **LangChain** - AI agent framework
- **MCP** - Model Context Protocol
- **APScheduler** - Job scheduling
- **Python 3.10+** - Application runtime
- **Node.js 18+** - MCP server

## Quick Setup (Using Mock Server)

```bash
# 1. Run setup script
./setup_mock.sh

# 2. Add API key to .env
nano .env  # Add ANTHROPIC_API_KEY or OPENAI_API_KEY

# 3. Test it works
source venv/bin/activate
python cli.py test-mcp

# 4. Generate content (no posting)
python cli.py generate "Multi-agent systems with LangGraph"

# 5. Create mock post
python cli.py post "Testing my automated agent!" --style professional

# 6. Start scheduled posting
python main.py
```

## Production Setup (Real LinkedIn)

See detailed guides:
- `QUICKSTART.md` - Fast setup guide
- `SETUP.md` - Comprehensive setup
- `LINKEDIN_TOKEN_SETUP.md` - Get LinkedIn access token
- `ARCHITECTURE.md` - System design

## File Structure

```
linkedin-mcp-agent/
├── main.py                  # Main application
├── content_generator.py     # LangChain agent for content creation
├── mcp_linkedin_client.py   # MCP client for LinkedIn
├── scheduler.py             # APScheduler for automation
├── topic_loader.py          # Topic management from YAML
├── cli.py                   # Command-line interface
├── topics.yaml              # Weekly topic configuration
├── .env.example             # Environment template
├── requirements.txt         # Python dependencies
│
├── mcp-server-mock/         # Mock server for testing
│   ├── index.js            # No LinkedIn auth required
│   └── package.json
│
├── mcp-server-example/      # Real LinkedIn MCP server
│   ├── index.js            # Requires LinkedIn OAuth
│   └── package.json
│
└── docs/
    ├── QUICKSTART.md        # 10-minute setup
    ├── SETUP.md             # Detailed guide
    ├── LINKEDIN_TOKEN_SETUP.md  # OAuth setup
    └── ARCHITECTURE.md      # System design
```

## Usage Examples

### Test Content Generation
```bash
python cli.py generate "System design patterns for microservices" \
  --context "Focus on scalability and resilience" \
  --style technical
```

### Manual Post
```bash
python cli.py post "Excited to share my latest project!" \
  --style professional
```

### Test MCP Connection
```bash
python cli.py test-mcp --test-profile
```

### Start Scheduled Agent
```bash
python main.py
# Posts automatically at configured time (default: 9:00 AM)
```

## Configuration

### Daily Topics (`topics.yaml`)
```yaml
topics:
  monday:
    topic: "System Design and Architecture"
    context: "Scalable patterns and best practices"
    style: "technical"
  tuesday:
    topic: "AI and Machine Learning"
    context: "Practical applications and insights"
    style: "professional"
  # ... customize for each day
```

### Environment Variables (`.env`)
```bash
# LLM API Key (choose one)
ANTHROPIC_API_KEY=sk-ant-xxxxx
OPENAI_API_KEY=sk-xxxxx

# MCP Server
MCP_SERVER_PATH=/path/to/mcp-server-mock/index.js

# Scheduling
POST_TIME=09:00
POST_TIMEZONE=America/Phoenix

# Content
POST_STYLE=professional
MAX_POST_LENGTH=3000
```

## What Makes This Special?

### 🎯 Production-Ready
- Comprehensive error handling
- Detailed logging
- Configurable scheduling
- Multiple deployment options

### 🧠 Intelligent Content
- LangChain agents with custom tools
- Style customization (professional/casual/technical)
- Hashtag generation
- Trend integration

### 🔌 Modern Architecture
- MCP protocol integration
- Async/await patterns
- Modular component design
- Easy to extend

### 🧪 Developer-Friendly
- Mock server for testing
- CLI for manual control
- Comprehensive documentation
- Docker support

## Real-World Applications

- **Personal Branding**: Consistent LinkedIn presence
- **Content Marketing**: Automated thought leadership
- **Developer Advocacy**: Share technical insights
- **Job Searching**: Stay visible to recruiters
- **Knowledge Sharing**: Educate your network

## Extending the Agent

### Add New LangChain Tools
```python
# In content_generator.py
def get_latest_news(topic: str) -> str:
    # Integrate news API
    return recent_news

tools.append(Tool(
    name="GetNews",
    func=get_latest_news,
    description="Get latest news on a topic"
))
```

### Multiple Daily Posts
```python
# In main.py
agent.schedule_daily_post(hour=9, minute=0)   # Morning
agent.schedule_daily_post(hour=17, minute=0)  # Evening
```

### Add Images
Extend `mcp_linkedin_client.py` to support media uploads via LinkedIn API.

### Analytics Tracking
Integrate LinkedIn Analytics API to measure post performance.

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "MCP Connection Failed" | Check `MCP_SERVER_PATH` in `.env` |
| "No API Key Found" | Add `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` |
| "Module not found" | Run `pip install -r requirements.txt` |
| "LinkedIn token expired" | Regenerate token (see `LINKEDIN_TOKEN_SETUP.md`) |

## Contributing

Feel free to:
- Add new LangChain tools
- Improve prompts for better content
- Add support for images/videos
- Implement analytics tracking
- Create web UI dashboard

## License

MIT License - feel free to use for personal or commercial projects!

## Support

- Check logs: `tail -f linkedin_agent.log`
- Test components: Use `cli.py` commands
- Read docs: All guides in project root
- Debug mode: Set logging to DEBUG in code

---

**Built with**: LangChain • MCP • Python • Node.js • APScheduler
