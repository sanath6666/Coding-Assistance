from llama_cpp import Llama
from config import MODEL_CONFIG, DEFAULT_MODEL
import warnings

class LLMHandler:
    def __init__(self, model_name=DEFAULT_MODEL):
        self.model_name = model_name
        self.model_config = MODEL_CONFIG.get(model_name)
        if not self.model_config:
            raise ValueError(f"Model {model_name} not found in configuration")
        
        self.llm = None
        
    def load_model(self):
        """Load the LLM model"""
        if self.llm is None:
            print(f"Loading {self.model_name} model...")
            self.llm = Llama(
                model_path=str(self.model_config["path"]),
                n_ctx=self.model_config["n_ctx"],
                verbose=False
            )
            
    def generate(self, prompt, max_tokens=512, temperature=None):
        """Generate text from the LLM"""
        if self.llm is None:
            self.load_model()
            
        temp = temperature if temperature is not None else self.model_config["temperature"]
        
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            output = self.llm(
                prompt,
                max_tokens=max_tokens,
                temperature=temp,
                echo=False,
                stop=["```"]
            )
            
        return output["choices"][0]["text"].strip()