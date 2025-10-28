import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()
print("✅ .env loaded")

class GeminiClient:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("❌ GEMINI_API_KEY missing in environment variables.")
        
        # Configure the library with API key
        genai.configure(api_key=api_key)
        
        # ✅ Use a valid Gemini model
        self.model = genai.GenerativeModel("models/gemini-2.0-flash-exp")
        print("✅ Gemini client initialized successfully with gemini-2.0-flash-exp")
    
    def _safe_extract_text(self, response) -> str:
        """Safely extract text from response or candidates"""
        try:
            # Check if response was blocked
            if hasattr(response, 'prompt_feedback'):
                feedback = response.prompt_feedback
                if hasattr(feedback, 'block_reason') and feedback.block_reason:
                    return f"(⚠️ Response blocked: {feedback.block_reason})"
            
            # Try direct text access
            if hasattr(response, "text") and response.text:
                return response.text
            
            # Try extracting from candidates
            if hasattr(response, "candidates") and response.candidates:
                parts = []
                for cand in response.candidates:
                    # Check finish reason
                    if hasattr(cand, 'finish_reason'):
                        finish_reason = cand.finish_reason
                        # 1 = STOP (normal), 2 = MAX_TOKENS, 3 = SAFETY, 4 = RECITATION, 5 = OTHER
                        if finish_reason == 3:
                            return "(⚠️ Response blocked by safety filters)"
                        elif finish_reason == 4:
                            return "(⚠️ Response blocked due to recitation)"
                    
                    content = getattr(cand, "content", None)
                    if content and getattr(content, "parts", None):
                        for part in content.parts:
                            if getattr(part, "text", None):
                                parts.append(part.text)
                
                if parts:
                    return "\n".join(parts)
            
            return "(⚠️ No valid text returned by model)"
        
        except Exception as e:
            return f"(⚠️ Error extracting text: {str(e)})"
    
    def generate_text(self, prompt: str, max_tokens: int = 2048) -> str:
        """Generate text using Gemini model with relaxed safety settings"""
        try:
            # Configure safety settings to be less restrictive
            safety_settings = {
                genai.types.HarmCategory.HARM_CATEGORY_HATE_SPEECH: genai.types.HarmBlockThreshold.BLOCK_NONE,
                genai.types.HarmCategory.HARM_CATEGORY_HARASSMENT: genai.types.HarmBlockThreshold.BLOCK_NONE,
                genai.types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: genai.types.HarmBlockThreshold.BLOCK_NONE,
                genai.types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: genai.types.HarmBlockThreshold.BLOCK_NONE,
            }
            
            generation_config = genai.types.GenerationConfig(
                max_output_tokens=max_tokens,
                temperature=0.7,
                top_p=0.9,
                top_k=40
            )
            
            response = self.model.generate_content(
                prompt,
                generation_config=generation_config,
                safety_settings=safety_settings
            )
            
            return self._safe_extract_text(response)
        
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Error generating text: {error_msg}")
            
            # Provide helpful error messages
            if "finish_reason" in error_msg:
                return "(⚠️ Response blocked by safety filters - try rephrasing your prompt)"
            elif "quota" in error_msg.lower():
                return "(⚠️ API quota exceeded - check your usage limits)"
            elif "invalid" in error_msg.lower():
                return "(⚠️ Invalid request - check your prompt format)"
            
            return f"(❌ Error: {error_msg})"
    
    def chat_with_context(self, messages: list, max_tokens: int = 2048) -> str:
        """Chat with conversation context"""
        try:
            # Configure safety settings
            safety_settings = {
                genai.types.HarmCategory.HARM_CATEGORY_HATE_SPEECH: genai.types.HarmBlockThreshold.BLOCK_NONE,
                genai.types.HarmCategory.HARM_CATEGORY_HARASSMENT: genai.types.HarmBlockThreshold.BLOCK_NONE,
                genai.types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: genai.types.HarmBlockThreshold.BLOCK_NONE,
                genai.types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: genai.types.HarmBlockThreshold.BLOCK_NONE,
            }
            
            chat = self.model.start_chat(history=[])
            
            if messages:
                latest_message = messages[-1].get('content', '')
                response = chat.send_message(
                    latest_message,
                    safety_settings=safety_settings
                )
                return self._safe_extract_text(response)
            
            return ""
        
        except Exception as e:
            print(f"❌ Error in chat: {str(e)}")
            return f"(❌ Error in chat: {str(e)})"

# Singleton instance for reuse
gemini_client = GeminiClient()