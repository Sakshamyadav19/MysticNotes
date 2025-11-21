import json
import requests
import re
import threading
import time
import uuid
from typing import Dict, List, Optional, Any
from urllib.parse import urljoin
from config import Config

class NotionMCPService:
    """
    Client for interacting with the Notion MCP server via MCPTotal.
    Uses SSE for transport and JSON-RPC for messages.
    Handles asynchronous responses via SSE.
    """
    def __init__(self):
        self.base_url = Config.NOTION_MCP_URL
        self.api_key = Config.NOTION_MCP_KEY
        self.post_endpoint = None
        self.sse_thread = None
        self.stop_event = threading.Event()
        self.endpoint_ready = threading.Event()
        self.pending_requests = {} # id -> {event, response}
        self.request_lock = threading.Lock()

    def _get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "text/event-stream",
            "Content-Type": "application/json"
        }

    def get_related_notes(self, topic: str) -> str:
        """
        Fetches related notes from Notion using the available MCP tool.
        """
        self.stop_event.clear()
        self.endpoint_ready.clear()
        self.post_endpoint = None
        self.pending_requests = {}
        
        # Start SSE in a separate thread
        self.sse_thread = threading.Thread(target=self._sse_worker)
        self.sse_thread.daemon = True
        self.sse_thread.start()
        
        try:
            # Wait for endpoint
            if not self.endpoint_ready.wait(timeout=10):
                print("[NotionMCP] Timeout waiting for SSE endpoint.")
                return ""
            
            if not self.post_endpoint:
                print("[NotionMCP] No endpoint received.")
                return ""

            # 2. Discover tools
            print("[NotionMCP] Discovering tools...")
            tools_response = self._rpc_request("tools/list", {})
            if not tools_response or "tools" not in tools_response:
                print("[NotionMCP] No tools found.")
                return ""

            tools = tools_response["tools"]
            selected_tool = None
            
            # Prioritize tools: 'ask', 'chat', 'search', 'query'
            for tool in tools:
                name = tool["name"].lower()
                if "ask" in name or "chat" in name:
                    selected_tool = tool
                    break
            
            if not selected_tool:
                for tool in tools:
                    name = tool["name"].lower()
                    if "search" in name or "query" in name:
                        selected_tool = tool
                        break
            
            if not selected_tool and tools:
                selected_tool = tools[0]

            if not selected_tool:
                print("[NotionMCP] No suitable tool found.")
                return ""

            tool_name = selected_tool["name"]
            print(f"[NotionMCP] Using tool: {tool_name}")

            # 3. Construct Arguments
            args = {}
            schema = selected_tool.get("inputSchema", {})
            props = schema.get("properties", {})
            
            prompt_text = f"Find and summarize information related to: {topic}. Extract key facts and details."
            
            if "prompt" in props:
                args["prompt"] = prompt_text
            elif "query" in props:
                args["query"] = topic 
            elif "question" in props:
                args["question"] = prompt_text
            else:
                if props:
                    first_prop = list(props.keys())[0]
                    args[first_prop] = prompt_text

            # 4. Call the tool
            print(f"[NotionMCP] Calling tool with args: {args.keys()}")
            result = self._rpc_request("tools/call", {
                "name": tool_name,
                "arguments": args
            })
            
            if result and "content" in result:
                text_content = []
                for item in result["content"]:
                    if item["type"] == "text":
                        text_content.append(item["text"])
                return "\n\n".join(text_content)
            
            return ""
            
        except Exception as e:
            print(f"[NotionMCP] Error: {e}")
            return ""
        finally:
            # Stop SSE thread
            self.stop_event.set()
            if self.sse_thread and self.sse_thread.is_alive():
                self.sse_thread.join(timeout=2)

    def _sse_worker(self):
        """Background thread to handle SSE connection."""
        try:
            sse_url = self.base_url
            if sse_url.endswith("/mcp"):
                sse_url = sse_url[:-4] + "/sse"
            elif not sse_url.endswith("/sse"):
                 sse_url = f"{sse_url}/sse"

            print(f"[NotionMCP] Connecting to SSE: {sse_url}")
            with requests.get(sse_url, headers=self._get_headers(), stream=True, timeout=30) as response:
                if response.status_code != 200:
                    print(f"[NotionMCP] SSE Connection Failed: {response.status_code}")
                    self.endpoint_ready.set()
                    return
                    
                for line in response.iter_lines():
                    if self.stop_event.is_set():
                        break
                    if line:
                        decoded_line = line.decode('utf-8')
                        if decoded_line.startswith("event: endpoint"):
                            continue
                        if decoded_line.startswith("data: "):
                            data_str = decoded_line[6:].strip()
                            # Check if it's the endpoint or a JSON message
                            if data_str.startswith("/") or data_str.startswith("http"):
                                # It's the endpoint
                                if data_str.startswith("/"):
                                    self.post_endpoint = urljoin(self.base_url, data_str)
                                else:
                                    self.post_endpoint = data_str
                                self.endpoint_ready.set()
                            else:
                                # Try to parse as JSON-RPC response
                                try:
                                    message = json.loads(data_str)
                                    if "id" in message:
                                        req_id = message["id"]
                                        with self.request_lock:
                                            if req_id in self.pending_requests:
                                                self.pending_requests[req_id]["response"] = message
                                                self.pending_requests[req_id]["event"].set()
                                except json.JSONDecodeError:
                                    pass # Ignore non-JSON data (like 'ping')
        except Exception as e:
            print(f"[NotionMCP] SSE Worker Error: {e}")
            self.endpoint_ready.set()

    def _rpc_request(self, method: str, params: Dict) -> Any:
        if not self.post_endpoint:
            return None
            
        req_id = str(uuid.uuid4())
        payload = {
            "jsonrpc": "2.0",
            "id": req_id,
            "method": method,
            "params": params
        }
        
        # Register pending request
        event = threading.Event()
        with self.request_lock:
            self.pending_requests[req_id] = {"event": event, "response": None}
            
        try:
            response = requests.post(self.post_endpoint, json=payload, headers=self._get_headers(), timeout=30)
            
            if response.status_code == 200:
                # Synchronous response
                data = response.json()
                if "result" in data:
                    return data["result"]
                if "error" in data:
                    print(f"[NotionMCP] RPC Error: {data['error']}")
                    return None
            elif response.status_code == 202:
                # Asynchronous response via SSE
                print(f"[NotionMCP] Request accepted (202), waiting for SSE response...")
                if event.wait(timeout=30):
                    with self.request_lock:
                        resp = self.pending_requests[req_id]["response"]
                    if resp:
                        if "result" in resp:
                            return resp["result"]
                        if "error" in resp:
                            print(f"[NotionMCP] RPC Error (SSE): {resp['error']}")
                else:
                    print("[NotionMCP] Timeout waiting for SSE response.")
            else:
                print(f"[NotionMCP] HTTP Error: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"[NotionMCP] RPC Request Failed: {e}")
        finally:
            with self.request_lock:
                if req_id in self.pending_requests:
                    del self.pending_requests[req_id]
        return None

notion_service = NotionMCPService()
