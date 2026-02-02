#!/usr/bin/env node
/**
 * Mock LinkedIn MCP Server
 * For development and testing without requiring real LinkedIn authentication
 * 
 * This server simulates LinkedIn API responses so you can test your agent
 * without setting up OAuth or making real posts.
 */

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";

// Mock database to store "posts"
const mockPosts = [];
let postIdCounter = 1;

// Mock LinkedIn profile
const mockProfile = {
  id: "mock-user-12345",
  firstName: "Test",
  lastName: "User",
  headline: "Software Engineer | AI Enthusiast",
  profilePicture: "https://example.com/profile.jpg",
  vanityName: "testuser",
};

// Initialize MCP Server
const server = new Server(
  {
    name: "linkedin-mcp-server-mock",
    version: "1.0.0",
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

console.error("=".repeat(60));
console.error("LinkedIn MCP Mock Server");
console.error("=".repeat(60));
console.error("Running in MOCK mode - no real LinkedIn posts will be made");
console.error("All posts are simulated and stored in memory only");
console.error("=".repeat(60));

// List available tools
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: "create_post",
        description: "Create a new LinkedIn post (MOCK - doesn't actually post)",
        inputSchema: {
          type: "object",
          properties: {
            text: {
              type: "string",
              description: "The text content of the post",
            },
            visibility: {
              type: "string",
              description: "Post visibility: PUBLIC, CONNECTIONS, or LOGGED_IN",
              enum: ["PUBLIC", "CONNECTIONS", "LOGGED_IN"],
              default: "PUBLIC",
            },
          },
          required: ["text"],
        },
      },
      {
        name: "get_profile",
        description: "Get the current user's LinkedIn profile information (MOCK)",
        inputSchema: {
          type: "object",
          properties: {},
        },
      },
      {
        name: "list_posts",
        description: "List all mock posts created in this session",
        inputSchema: {
          type: "object",
          properties: {},
        },
      },
    ],
  };
});

// Handle tool calls
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    if (name === "create_post") {
      // Simulate post creation
      const post = {
        id: `mock-post-${postIdCounter++}`,
        text: args.text,
        visibility: args.visibility || "PUBLIC",
        author: mockProfile.id,
        createdAt: new Date().toISOString(),
        likes: 0,
        comments: 0,
        shares: 0,
        url: `https://www.linkedin.com/feed/update/mock-post-${postIdCounter - 1}`,
      };

      mockPosts.push(post);

      // Log to console for visibility
      console.error("\n" + "=".repeat(60));
      console.error("📝 MOCK POST CREATED");
      console.error("=".repeat(60));
      console.error(`Post ID: ${post.id}`);
      console.error(`Visibility: ${post.visibility}`);
      console.error(`Created: ${post.createdAt}`);
      console.error(`\nContent (${args.text.length} chars):`);
      console.error("-".repeat(60));
      console.error(args.text);
      console.error("-".repeat(60));
      console.error(`Total mock posts in session: ${mockPosts.length}`);
      console.error("=".repeat(60) + "\n");

      return {
        content: [
          {
            type: "text",
            text: JSON.stringify(
              {
                success: true,
                message: "Mock post created successfully (not posted to real LinkedIn)",
                post: post,
                note: "This is a simulated response. No real LinkedIn post was made.",
              },
              null,
              2
            ),
          },
        ],
      };
    } else if (name === "get_profile") {
      console.error("\n📋 Mock profile info requested\n");

      return {
        content: [
          {
            type: "text",
            text: JSON.stringify(
              {
                success: true,
                profile: mockProfile,
                note: "This is mock profile data. Not from real LinkedIn.",
              },
              null,
              2
            ),
          },
        ],
      };
    } else if (name === "list_posts") {
      console.error(`\n📊 Listing ${mockPosts.length} mock posts from this session\n`);

      return {
        content: [
          {
            type: "text",
            text: JSON.stringify(
              {
                success: true,
                count: mockPosts.length,
                posts: mockPosts,
                note: "These are mock posts stored in memory only.",
              },
              null,
              2
            ),
          },
        ],
      };
    } else {
      throw new Error(`Unknown tool: ${name}`);
    }
  } catch (error) {
    console.error(`\n❌ Error in ${name}: ${error.message}\n`);
    
    return {
      content: [
        {
          type: "text",
          text: JSON.stringify({
            success: false,
            error: error.message,
          }),
        },
      ],
      isError: true,
    };
  }
});

// Start the server
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  
  console.error("✅ Mock LinkedIn MCP server running on stdio");
  console.error("Ready to receive requests...\n");
}

main().catch((error) => {
  console.error("Fatal error in main():", error);
  process.exit(1);
});
