# Code Enhancer

**Code Enhancer** is a Python-based tool that enhances existing code using local or remote LLMs (like Mistral or Phi models in GGUF format).

---

## 📁 Project Structure

code_enhancer/
├── env/ # Python virtual environment (ignored in Git)
├── models/ # Store GGUF LLM models here
│ ├── Mistral-7B-Instruct-v0.2.Q4_K_M.gguf
│ └── phi-2.Q4_0.gguf
├── enhanced_files/ # Enhanced code outputs
├── backups/ # Timestamped original file backups
├── main.py # Entry point for the tool
├── code_processor.py # Code splitting, processing, and validation logic
├── llm_handler.py # Interface for LLM model interactions
├── config.py # Environment variables and path config
├── requirements.txt # Dependencies