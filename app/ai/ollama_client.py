import json
import os
from datetime import date
from typing import List, override
from ollama import ChatResponse, chat
from pydantic import BaseModel
from app.ai.config_parser import config_save
from app.ai.llm_client import LLMClient
from app.ai_tools.tool import Tool

class ToolResponse(BaseModel):
    tools_needed: List[Tool]

class OllamaClient(LLMClient):
    def __init__(
        self,
        role: str,
        instructions: str,
        history: list[dict[str, str]],
        model: str,
    ):
        super().__init__(role, instructions, history, os.getenv("OLLAMA_URL"), model)

    @override
    async def generate_response(self, inputs):
        tools_needed: str = await self.desire_run_tool(inputs['prompt'], inputs['prompt'])
        tools_needed: dict[str, List[Tool]] = json.loads(tools_needed)
        tool_results = []
        for tool in tools_needed['tools_needed']:
            tool_result = await self.run_tool(Tool(tool), inputs['prompt'])
            tool_results.append(tool_result)

        messages = [
            {
                "role": "system",
                "content": f"{self.role}\n{self.instructions}\n" + f"Current date: {date.today().isoformat()}. " + "Use supplied search results for current events; do not reject " + "them only because they are newer than your training data."
            },
            *self.history,
            {
                "role": "user",
                "content": f"Question: {inputs['prompt']}\n" + f"Search results: {json.dumps(tool_results)}"
                
            },
        ]

        response: ChatResponse = chat(
            model=self.model,
            messages=messages,
            options={
                "temperature": 0.7,
                "top_p": 0.8,
                "top_k": 20,
                "repeat_penalty": 1.05,
                "num_ctx": 4096
            }
        )
        if not response:
            raise RuntimeError("Ollama returned an empty response")
        return response.message.content

    @override
    async def run_tool(self, tool_type: Tool, inputs):
        if (tool_type == Tool.WEB_SEARCH):
            formatted_inputs = {
                "query": inputs
            }

        return await super().run_tool(tool_type, formatted_inputs)

    @override
    async def desire_run_tool(self, prompt: str, messages):
        tool_list = [Tool.WEB_SEARCH]
        prmpt = f"""
        You are given the following tools: {str(tool_list)}
        You may choose which ones you want to fulfill this users request: {str(messages)}
        """
        print(prmpt)
        tool_response: ChatResponse = chat(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": prmpt
                }
            ],
            format=ToolResponse.model_json_schema()
        )
        print(tool_response.message.content)
        return tool_response.message.content

        

    