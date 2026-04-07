import math


class Summarizer:
    """
    Auto-generates a 3-4 line summary of the policy text using smart chunking.
    Uses HuggingFace Transformers (BART/T5) strictly on isolated key points.
    """

    def __init__(self, use_transformers=True):
        self.use_transformers = use_transformers
        self.summarizer = None
        self.device = "cpu"

        if self.use_transformers:
            try:
                from transformers import pipeline
                import torch
                import warnings

                warnings.filterwarnings("ignore")  # Suppress HF warnings for clean logs
                cuda_available = torch.cuda.is_available()
                device = 0 if cuda_available else -1
                dtype = torch.float16 if cuda_available else torch.float32
                self.device = "cuda" if cuda_available else "cpu"

                print(f"[BACKEND TRACE] Loading FLAN-T5 summarizer on {self.device.upper()}...")
                self.summarizer = pipeline(
                    "text2text-generation",
                    model="google/flan-t5-small",
                    device=device,
                    torch_dtype=dtype,
                )

                if cuda_available:
                    print(f"[BACKEND TRACE] CUDA device: {torch.cuda.get_device_name(0)}")
            except Exception as e:
                print(f"[BACKEND TRACE] Transformers failed to load, fallback to extractive summary: {e}")
                self.use_transformers = False
                self.device = "cpu"

    def split_text(self, text: str, chunk_size=800):
        words = text.split()
        chunks = []
        for i in range(0, len(words), chunk_size):
            chunk = " ".join(words[i : i + chunk_size])
            chunks.append(chunk)
        return chunks

    def summarize_chunks(self, chunks: list):
        if not self.use_transformers or not self.summarizer:
            # Fast extractive slice
            return [" ".join(chunk.split(".")[:2]).strip() for chunk in chunks]

        summaries = []
        for chunk in chunks:
            if len(chunk.split()) < 30:
                continue  # Skip tiny noise
            try:
                summary = self.summarizer(
                    f"summarize: {chunk}",
                    max_length=60,
                    min_length=20,
                    do_sample=False,
                )
                summaries.append(summary[0]["generated_text"])
            except Exception as e:
                print(f"[BACKEND TRACE] Chunk summary skipped/failed: {e}")
        return summaries

    def smart_summarize(self, text: str):
        if not text:
            return "No structured key points available."

        print("[BACKEND TRACE] Splitting focused policy text into localized chunks...")
        chunks = self.split_text(text, 800)

        print(f"[BACKEND TRACE] Running NLP summarization across {len(chunks)} chunks on {self.device.upper()}...")
        summaries = self.summarize_chunks(chunks)

        return " ".join(summaries[:3]).replace(" .", ".").strip()

    def generate_summary(self, extracted_key_points: list, raw_text: str = "") -> str:
        """
        Takes explicitly extracted logic rules (Key Points) as the raw fuel.
        This drops the CPU compute time from 90 seconds to ~5 seconds.
        """
        key_text = " ".join(extracted_key_points)
        if not key_text.strip():
            print("[BACKEND TRACE] No key points detected. Generating fallback summary off raw ingestion.")
            key_text = raw_text[:1000]  # Fallback to 1000 for speed

        # VERY IMPORTANT: GPU helps, but large input STILL slows model. Hardcap at 1000 chars.
        key_text = key_text[:1000]

        return self.smart_summarize(key_text)
