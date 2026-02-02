"""
MCP LinkedIn Client
Handles communication with LinkedIn MCP server
"""
import asyncio
from typing import Optional, Dict, Any
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import logging
from contextlib import AsyncExitStack

logger = logging.getLogger(__name__)


class LinkedInMCPClient:
    """Client for interacting with LinkedIn via MCP server"""
    
    def __init__(self, server_path: str):
        self.server_path = server_path
        self.session: Optional[ClientSession] = None
        self.exit_stack = AsyncExitStack()

        
    async def __aenter__(self):
        """Async context manager entry"""
        await self.connect(self.server_path)
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        msg = await self.disconnect()
        logger.info(f"Exiting LinkedIn MCP client with message: ")
    async def connect(self, server_script_path: str):
        """Establish connection to LinkedIn MCP server"""
        is_python = server_script_path.endswith('.py')
        is_js = server_script_path.endswith('.js')
        if not (is_python or is_js):
            raise ValueError("Server script must be a .py or .js file")

        command = "python" if is_python else "node"
        try:

            server_params = StdioServerParameters(
                command=command,
                args=[server_script_path],
                env=None
            )

            stdio_transport = await self.exit_stack.enter_async_context(stdio_client(server_params))
            self.stdio, self.write = stdio_transport
            self.session = await self.exit_stack.enter_async_context(ClientSession(self.stdio, self.write))

            await self.session.initialize()  
            logger.info("Successfully connected to LinkedIn MCP server")     
        except Exception as e: 
            logger.error(f"Failed to connect to LinkedIn MCP server: {e}")
            raise
        
    # async def connect(self):
    #     """Establish connection to LinkedIn MCP server"""
    #     try:
    #         server_params = StdioServerParameters(
    #             command="node",
    #             args=[self.server_path],
    #             env=None
    #         )
    #         print('server param',server_params)
    #         self.stdio_transport =  stdio_client(server_params)
    #         # print(self.stdio_transport)
    #         self.session = self.stdio_transport[1]
            
    #         # Initialize the session
    #         await self.session.initialize()
            
    #         logger.info("Successfully connected to LinkedIn MCP server")
            
    #     except Exception as e:
    #         logger.error(f"Failed to connect to LinkedIn MCP server: {e}")
    #         raise
            
    async def disconnect(self):
        """Close connection to LinkedIn MCP server"""
        return  await self.exit_stack.aclose()

        # if self.session:
        #     try:
        #         # Clean up session
        #         logger.info("Disconnected from LinkedIn MCP server")
        #     except Exception as e:
        #         logger.error(f"Error disconnecting: {e}")
                
    async def create_post(self, content: str, visibility: str = "PUBLIC") -> Dict[str, Any]:
        """
        Create a LinkedIn post
        
        Args:
            content: Post text content
            visibility: Post visibility (PUBLIC, CONNECTIONS, LOGGED_IN)
            
        Returns:
            Response from LinkedIn API
        """
        if not self.session:
            raise RuntimeError("Not connected to MCP server. Call connect() first.")
            
        try:
            # Call the create_post tool via MCP
            result = await self.session.call_tool(
                "create_post",
                arguments={
                    "text": content,
                    "visibility": visibility
                }
            )
            
            logger.info(f"Post created successfully: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to create post: {e}")
            raise
            
    async def get_profile_info(self) -> Dict[str, Any]:
        """Get current user's LinkedIn profile information"""
        if not self.session:
            raise RuntimeError("Not connected to MCP server. Call connect() first.")
            
        try:
            result = await self.session.call_tool("get_profile", arguments={})
            return result
        except Exception as e:
            logger.error(f"Failed to get profile: {e}")
            raise
            
    async def list_available_tools(self) -> list:
        """List all available tools from the LinkedIn MCP server"""
        if not self.session:
            raise RuntimeError("Not connected to MCP server. Call connect() first.")
            
        try:
            tools = await self.session.list_tools()
            return tools
        except Exception as e:
            logger.error(f"Failed to list tools: {e}")
            raise


# Example usage
async def main():
    """Example usage of LinkedIn MCP Client"""
    client = LinkedInMCPClient("/Users/adarsha/Downloads/linkedin-mcp-agent 6/mcp-server-mock/index.js")
    # print('client',len(client.list_available_tools()) )   
    async with client:
        # List available tools
        tools = await client.list_available_tools()
        print(f"Available tools: {len(tools.tools)}")
        
        # Create a post
        result = await client.create_post(
            content="Excited to share insights on AI automation! 🚀",
            visibility="PUBLIC"
        )
        # print(f"Post result: {result}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
