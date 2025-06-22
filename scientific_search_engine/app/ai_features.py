from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
import torch

class Summarizer:
    def __init__(self, model_name="sshleifer/distilbart-cnn-6-6"):
        """
        Initializes the summarization pipeline using a pre-trained model from Hugging Face.

        Args:
            model_name (str): The name of the pre-trained summarization model.
                              Defaults to "sshleifer/distilbart-cnn-6-6", a good balance of
                              performance and size for abstract summarization.
        """
        try:
            # Check if CUDA is available and set device accordingly
            # self.device = 0 if torch.cuda.is_available() else -1 # 0 for GPU, -1 for CPU
            # Forcing CPU due to potential environment constraints, can be changed later
            print("Initializing summarizer on CPU...")
            self.device = -1

            # It's good practice to load tokenizer and model explicitly for more control,
            # especially if troubleshooting or needing specific configurations.
            # However, pipeline handles this well for standard cases.
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

            self.summarization_pipeline = pipeline(
                "summarization",
                model=self.model,
                tokenizer=self.tokenizer,
                device=self.device # Use -1 for CPU, 0 for first GPU etc.
            )
            print(f"Summarization pipeline loaded successfully with model: {model_name} on {'GPU' if self.device >= 0 else 'CPU'}.")
        except Exception as e:
            print(f"Error initializing summarization pipeline with model {model_name}: {e}")
            print("This might be due to model download issues or compatibility problems.")
            print("Ensure you have `transformers` and `torch` installed, and internet connectivity.")
            self.summarization_pipeline = None

    def summarize_text(self, text, max_length=150, min_length=30, truncation=True):
        """
        Generates a summary for the given text.

        Args:
            text (str): The text to summarize.
            max_length (int): The maximum length of the summary.
            min_length (int): The minimum length of the summary.
            truncation (bool): Whether to truncate the input text if it's too long for the model.

        Returns:
            str: The generated summary, or an error message if summarization fails.
        """
        if not self.summarization_pipeline:
            return "Error: Summarization pipeline not available."
        if not text or not isinstance(text, str) or not text.strip():
            return "Error: Input text is empty or invalid."

        try:
            # The pipeline expects a list of texts
            summary_list = self.summarization_pipeline(
                [text],
                max_length=max_length,
                min_length=min_length,
                do_sample=False, # Using default (greedy) decoding
                truncation=truncation # Ensure input is truncated if longer than model's max input size
            )
            # The result is a list of dictionaries, e.g., [{'summary_text': '...'}]
            return summary_list[0]['summary_text']
        except Exception as e:
            # Catching issues that might occur if text is too short after preprocessing by tokenizer, etc.
            print(f"Error during text summarization: {e}")
            # Provide a more informative error or a fallback
            if "too short" in str(e):
                 return "Input text is too short to generate a meaningful summary after tokenization."
            return "Error: Failed to generate summary."

if __name__ == '__main__':
    # Example Usage
    summarizer = Summarizer()
    if summarizer.summarization_pipeline:
        example_text_long = (
            "Scientific inquiry is a multifaceted process that humanity has employed for centuries "
            "to understand the natural world and the universe. It begins with observation, where "
            "scientists notice patterns or anomalies that spark curiosity. This leads to the "
            "formulation of a hypothesis, a testable explanation for the observed phenomena. "
            "Experimental design is crucial at this stage, ensuring that tests are fair, "
            "controlled, and replicable. Data collected from these experiments are then meticulously "
            "analyzed, often using statistical methods to determine significance and draw "
            "conclusions. Results are typically disseminated through peer-reviewed publications, "
            "allowing other scientists to scrutinize, validate, or build upon the findings. "
            "This iterative cycle of observation, hypothesis, experimentation, analysis, and "
            "communication is the bedrock of scientific progress, leading to technological "
            "advancements and a deeper comprehension of the complex systems that govern our existence. "
            "The collaborative nature of science, transcending geographical and cultural boundaries, "
            "further accelerates the accumulation of knowledge."
        )
        print(f"\nOriginal Text (Long):\n{example_text_long}")
        summary_long = summarizer.summarize_text(example_text_long, max_length=50, min_length=15)
        print(f"\nSummary (Long Text):\n{summary_long}")

        example_text_short = "Photosynthesis is a process used by plants to convert light energy into chemical energy."
        print(f"\nOriginal Text (Short):\n{example_text_short}")
        summary_short = summarizer.summarize_text(example_text_short, max_length=20, min_length=5)
        print(f"\nSummary (Short Text):\n{summary_short}")

        example_text_very_short = "Sun is hot."
        print(f"\nOriginal Text (Very Short):\n{example_text_very_short}")
        summary_very_short = summarizer.summarize_text(example_text_very_short, max_length=10, min_length=2)
        print(f"\nSummary (Very Short Text):\n{summary_very_short}")

    else:
        print("Summarizer could not be initialized. Please check errors.")
