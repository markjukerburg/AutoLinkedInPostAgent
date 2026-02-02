"""
CLI tool for managing LinkedIn posts
Allows manual posting and testing without scheduler
"""
import asyncio
import argparse
import os
import sys
from dotenv import load_dotenv

from content_generator import LinkedInContentGenerator
from mcp_linkedin_client import LinkedInMCPClient
from main import LinkedInAgent


async def manual_post(args):
    """Manually create and post content"""
    load_dotenv()
    
    # Initialize agent
    agent = LinkedInAgent(
        mcp_server_path=os.getenv("MCP_SERVER_PATH"),
        llm_provider="anthropic",
        llm_model="claude-sonnet-4-5-20250929",
        api_key=os.getenv("ANTHROPIC_API_KEY"),
        post_style=args.style
    )
    
    # Create and post
    result = await agent.create_and_post(
        topic=args.topic,
        context=args.context,
        visibility=args.visibility
    )
    
    if result["success"]:
        print("\n✅ Post published successfully!")
        print("\nContent:")
        print("-" * 60)
        print(result["content"])
        print("-" * 60)
    else:
        print(f"\n❌ Failed to publish post: {result['error']}")
        

async def test_content_generation(args):
    """Test content generation without posting"""
    load_dotenv()
    
    generator = LinkedInContentGenerator(
        llm_provider="anthropic",
        model="claude-sonnet-4-5-20250929",
        api_key=os.getenv("ANTHROPIC_API_KEY"),
        style=args.style
    )
    
    print(f"\n🤖 Generating content for topic: {args.topic}")
    content = await generator.generate_post(args.topic, args.context)
    
    print("\n📝 Generated Content:")
    print("=" * 60)
    print(content)
    print("=" * 60)
    print(f"\nLength: {len(content)} characters")
    

async def test_mcp_connection(args):
    """Test MCP server connection"""
    load_dotenv()
    
    mcp_path = os.getenv("MCP_SERVER_PATH")
    
    print(f"\n🔌 Testing connection to MCP server at: {mcp_path}")
    
    try:
        async with LinkedInMCPClient(mcp_path) as client:
            print("✅ Successfully connected to MCP server")
            
            # List available tools
            tools = await client.list_available_tools()
            print(f"\n📋 Available tools: {len(tools.tools)}")
            for tool in tools.tools:
                print(f"  - {tool.name}: {tool.description}")
                
            # Get profile info
            if args.test_profile:
                print("\n👤 Getting profile info...")
                profile = await client.get_profile_info()
                print(f"Profile: {profile}")
                
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        

def main():
    """CLI entry point"""
    parser = argparse.ArgumentParser(
        description="LinkedIn Agent CLI - Manual posting and testing"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    
    # Post command
    post_parser = subparsers.add_parser("post", help="Create and publish a post")
    post_parser.add_argument("topic", help="Topic for the post")
    post_parser.add_argument(
        "--context",
        help="Additional context or details",
        default=None
    )
    post_parser.add_argument(
        "--style",
        choices=["professional", "casual", "technical"],
        default="professional",
        help="Post style"
    )
    post_parser.add_argument(
        "--visibility",
        choices=["PUBLIC", "CONNECTIONS", "LOGGED_IN"],
        default="PUBLIC",
        help="Post visibility"
    )
    
    # Generate command (test without posting)
    gen_parser = subparsers.add_parser("generate", help="Generate content without posting")
    gen_parser.add_argument("topic", help="Topic for the post")
    gen_parser.add_argument("--context", help="Additional context", default=None)
    gen_parser.add_argument(
        "--style",
        choices=["professional", "casual", "technical"],
        default="professional",
        help="Post style"
    )
    
    # Test MCP command
    test_parser = subparsers.add_parser("test-mcp", help="Test MCP server connection")
    test_parser.add_argument(
        "--test-profile",
        action="store_true",
        help="Also test profile retrieval"
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
        
    # Execute command
    if args.command == "post":
        asyncio.run(manual_post(args))
    elif args.command == "generate":
        asyncio.run(test_content_generation(args))
    elif args.command == "test-mcp":
        asyncio.run(test_mcp_connection(args))


if __name__ == "__main__":
    main()
