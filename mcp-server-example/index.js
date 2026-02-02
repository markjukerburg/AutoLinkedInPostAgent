// LinkedIn MCP Server Example
// This is a template for creating a LinkedIn MCP server
// Install dependencies: npm install @modelcontextprotocol/sdk linkedin-api-client

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";

// LinkedIn API client (you'll need to implement or use a library)
class LinkedInClient {
  constructor(accessToken) {
    this.accessToken = accessToken;
    this.baseUrl = "https://api.linkedin.com/v2";
  }

  async createPost(text, visibility = "PUBLIC") {
    // Implementation for creating a LinkedIn post
    // This is a simplified example - real implementation needs proper OAuth
    const response = await fetch(`${this.baseUrl}/ugcPosts`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${this.accessToken}`,
        "Content-Type": "application/json",
        "X-Restli-Protocol-Version": "2.0.0",
      },
      body: JSON.stringify({
        author: `urn:li:person:${await this.getPersonId()}`,
        lifecycleState: "PUBLISHED",
        specificContent: {
          "com.linkedin.ugc.ShareContent": {
            shareCommentary: {
              text: text,
            },
            shareMediaCategory: "NONE",
          },
        },
        visibility: {
          "com.linkedin.ugc.MemberNetworkVisibility": visibility,
        },
      }),
    });

    return await response.json();
  }

  async getProfile() {
    // Get current user's profile
    const response = await fetch(`${this.baseUrl}/me`, {
      headers: {
        Authorization: `Bearer ${this.accessToken}`,
      },
    });

    return await response.json();
  }

  async getPersonId() {
    // Helper to get person ID for posts
    const profile = await this.getProfile();
    return profile.id;
  }
}

// Initialize MCP Server
const server = new Server(
  {
    name: "linkedin-mcp-server",
    version: "1.0.0",
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

// Get LinkedIn access token from environment
const LINKEDIN_ACCESS_TOKEN = process.env.LINKEDIN_ACCESS_TOKEN;

if (!LINKEDIN_ACCESS_TOKEN) {
  console.error("LINKEDIN_ACCESS_TOKEN environment variable is required");
  process.exit(1);
}

const linkedInClient = new LinkedInClient(LINKEDIN_ACCESS_TOKEN);

// List available tools
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: "create_post",
        description: "Create a new LinkedIn post",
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
        description: "Get the current user's LinkedIn profile information",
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
      const result = await linkedInClient.createPost(
        args.text,
        args.visibility || "PUBLIC"
      );

      return {
        content: [
          {
            type: "text",
            text: JSON.stringify(result, null, 2),
          },
        ],
      };
    } else if (name === "get_profile") {
      const profile = await linkedInClient.getProfile();

      return {
        content: [
          {
            type: "text",
            text: JSON.stringify(profile, null, 2),
          },
        ],
      };
    } else {
      throw new Error(`Unknown tool: ${name}`);
    }
  } catch (error) {
    return {
      content: [
        {
          type: "text",
          text: `Error: ${error.message}`,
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
  console.error("LinkedIn MCP server running on stdio");
}

main().catch((error) => {
  console.error("Fatal error in main():", error);
  process.exit(1);
});
