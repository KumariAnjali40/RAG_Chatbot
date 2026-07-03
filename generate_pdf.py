from fpdf import FPDF

class PDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 16)
        self.set_fill_color(30, 80, 160)
        self.set_text_color(255, 255, 255)
        self.cell(190, 14, "Artificial Intelligence: A Complete Guide", fill=True, new_x="LMARGIN", new_y="NEXT", align="C")
        self.set_text_color(0, 0, 0)
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")

    def section_title(self, title):
        self.ln(4)
        self.set_font("Helvetica", "B", 13)
        self.set_fill_color(220, 235, 255)
        self.set_text_color(20, 60, 140)
        self.cell(190, 10, title, fill=True, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.ln(2)

    def body(self, text):
        self.set_font("Helvetica", "", 11)
        self.multi_cell(190, 7, text)
        self.ln(2)

    def bullet(self, items):
        self.set_font("Helvetica", "", 10)
        for item in items:
            self.multi_cell(190, 7, f"  - {item}")
        self.ln(2)

    def sub_title(self, text):
        self.set_font("Helvetica", "B", 11)
        self.cell(190, 8, text, new_x="LMARGIN", new_y="NEXT")

    def stat_row(self, label, value):
        self.set_font("Helvetica", "B", 11)
        self.cell(90, 8, label)
        self.set_font("Helvetica", "", 11)
        self.cell(100, 8, value, new_x="LMARGIN", new_y="NEXT")


pdf = PDF()
pdf.set_margins(10, 10, 10)
pdf.set_auto_page_break(auto=True, margin=15)
pdf.add_page()

# ── Introduction ──────────────────────────────────────────────────────
pdf.section_title("1. Introduction to Artificial Intelligence")
pdf.body(
    "Artificial Intelligence (AI) refers to the simulation of human intelligence processes by computer "
    "systems. These processes include learning, reasoning, problem-solving, perception, and language "
    "understanding. AI was formally founded as an academic discipline in 1956 at a workshop held at "
    "Dartmouth College by John McCarthy, Marvin Minsky, Nathaniel Rochester, and Claude Shannon."
)
pdf.body(
    "Today, AI is one of the fastest-growing fields in technology. The global AI market was valued at "
    "$142.3 billion in 2023 and is projected to reach $1.8 trillion by 2030, growing at a CAGR of 37.3%."
)

# ── History ───────────────────────────────────────────────────────────
pdf.section_title("2. History of Artificial Intelligence")
pdf.body("Key milestones in the history of AI:")
pdf.bullet([
    "1943 - Warren McCulloch and Walter Pitts published the first mathematical model of a neural network.",
    "1950 - Alan Turing proposed the Turing Test in Computing Machinery and Intelligence.",
    "1956 - The term Artificial Intelligence was coined by John McCarthy at the Dartmouth Conference.",
    "1966 - ELIZA, the first chatbot, was created at MIT by Joseph Weizenbaum.",
    "1997 - IBM's Deep Blue defeated world chess champion Garry Kasparov.",
    "2011 - IBM's Watson won Jeopardy! against human champions.",
    "2012 - Deep learning breakthrough: AlexNet won the ImageNet competition by a large margin.",
    "2016 - Google DeepMind's AlphaGo defeated world Go champion Lee Sedol 4-1.",
    "2017 - Google introduced the Transformer architecture, revolutionizing NLP.",
    "2020 - OpenAI released GPT-3 with 175 billion parameters.",
    "2022 - ChatGPT launched, reaching 100 million users in just 2 months.",
    "2023 - GPT-4, Claude, and Gemini released. AI became mainstream globally.",
    "2024 - Multimodal AI models became widely available for text, image, and audio tasks.",
])

# ── Types of AI ───────────────────────────────────────────────────────
pdf.section_title("3. Types of Artificial Intelligence")
pdf.sub_title("3.1 Narrow AI (Weak AI)")
pdf.body(
    "Narrow AI is designed to perform a specific task. It operates under a limited set of constraints "
    "and is the most common form of AI today. Examples include Siri, Alexa, Google Search, "
    "Netflix recommendations, and spam filters. Narrow AI cannot generalize beyond its specific task."
)
pdf.sub_title("3.2 General AI (Strong AI)")
pdf.body(
    "General AI refers to a system that can perform any intellectual task that a human can do. "
    "It would understand context, reason, learn from experience, and apply knowledge across domains. "
    "As of 2024, General AI does not yet exist. Researchers estimate it could emerge between 2030-2060."
)
pdf.sub_title("3.3 Super AI")
pdf.body(
    "Super AI is a hypothetical form of AI that surpasses human intelligence in every domain. "
    "It remains theoretical and is a major topic among researchers, ethicists, and technologists."
)

# ── Machine Learning ──────────────────────────────────────────────────
pdf.add_page()
pdf.section_title("4. Machine Learning")
pdf.body(
    "Machine Learning (ML) is a subset of AI that gives computers the ability to learn from data "
    "without being explicitly programmed. The term was coined by Arthur Samuel in 1959. ML algorithms "
    "build a model based on sample data to make predictions or decisions."
)
pdf.body("Four main types of machine learning:")
pdf.bullet([
    "Supervised Learning: The algorithm learns from labeled training data. "
    "Examples: linear regression, decision trees, neural networks.",
    "Unsupervised Learning: The algorithm finds patterns in unlabeled data. "
    "Examples: k-means clustering, PCA, autoencoders.",
    "Semi-supervised Learning: Uses a small amount of labeled data with large unlabeled data.",
    "Reinforcement Learning: An agent learns by interacting with an environment and receiving rewards. "
    "Used in game playing, robotics, and autonomous driving.",
])
pdf.body(
    "Popular ML frameworks include TensorFlow (Google, 2015), PyTorch (Meta, 2016), "
    "scikit-learn (classical ML), and Keras (high-level neural network API)."
)

# ── Deep Learning ─────────────────────────────────────────────────────
pdf.section_title("5. Deep Learning")
pdf.body(
    "Deep Learning uses neural networks with many layers to learn data representations. "
    "It has achieved remarkable results in image recognition, speech recognition, NLP, and game playing."
)
pdf.body("Key deep learning architectures:")
pdf.bullet([
    "Convolutional Neural Networks (CNN): Primarily used for image recognition and computer vision.",
    "Recurrent Neural Networks (RNN): Designed for sequential data like time series and text.",
    "Long Short-Term Memory (LSTM): A type of RNN that solves the vanishing gradient problem.",
    "Transformers: Introduced in 2017, now dominant for NLP. Used in BERT, GPT, Claude.",
    "Generative Adversarial Networks (GAN): Two networks compete to generate realistic data.",
    "Diffusion Models: Used in image generation (Stable Diffusion, DALL-E, Midjourney).",
])

# ── NLP ───────────────────────────────────────────────────────────────
pdf.section_title("6. Natural Language Processing (NLP)")
pdf.body(
    "NLP enables computers to understand, interpret, and generate human language. "
    "It combines computational linguistics with machine learning and deep learning."
)
pdf.bullet([
    "Text Classification: Spam detection, sentiment analysis, topic categorization.",
    "Named Entity Recognition (NER): Identifying persons, locations, organizations in text.",
    "Machine Translation: Google Translate, DeepL - translating between 100+ languages.",
    "Question Answering: Systems that answer questions from a document or knowledge base.",
    "Text Summarization: Automatically generating summaries of long documents.",
    "Chatbots and Virtual Assistants: ChatGPT, Claude, Gemini, Siri, Alexa.",
])
pdf.body(
    "Large Language Models like GPT-4 (OpenAI), Claude (Anthropic), Gemini (Google), and "
    "LLaMA (Meta) have transformed NLP. GPT-4 has approximately 1.8 trillion parameters. "
    "Claude 3 Opus supports a 200,000 token context window."
)

# ── RAG ───────────────────────────────────────────────────────────────
pdf.add_page()
pdf.section_title("7. Retrieval-Augmented Generation (RAG)")
pdf.body(
    "RAG combines information retrieval with text generation. Instead of relying solely on the "
    "model's training data, RAG retrieves relevant documents and uses them as context for answers."
)
pdf.body("How RAG works step by step:")
pdf.bullet([
    "Step 1 - Indexing: Documents are split into chunks and converted into vector embeddings.",
    "Step 2 - Storage: Embeddings are stored in a vector database (FAISS, Pinecone, Chroma).",
    "Step 3 - Retrieval: User question is embedded and similar chunks are found using cosine similarity.",
    "Step 4 - Generation: Retrieved chunks are passed as context to the LLM to generate an accurate answer.",
])
pdf.body(
    "RAG was introduced by Facebook AI Research in 2020. It reduces hallucination in LLMs and "
    "allows models to access up-to-date information without retraining. Popular vector databases "
    "include FAISS (Meta), Pinecone (cloud), Chroma (open-source), and Weaviate (open-source)."
)

# ── Applications ─────────────────────────────────────────────────────
pdf.section_title("8. Real-World Applications of AI")
pdf.sub_title("Healthcare")
pdf.body(
    "AI diagnoses diseases from medical images with accuracy exceeding human doctors in some cases. "
    "DeepMind's AlphaFold solved the protein folding problem in 2020. "
    "AI-powered drug discovery reduces development time from 12 years to under 4 years. "
    "The AI healthcare market is expected to reach $187 billion by 2030."
)
pdf.sub_title("Finance")
pdf.body(
    "AI detects fraudulent transactions in real time, saving banks over $27 billion annually. "
    "Algorithmic trading powered by AI accounts for over 60% of all US stock market trades. "
    "AI-powered robo-advisors manage over $1.4 trillion in assets globally."
)
pdf.sub_title("Autonomous Vehicles")
pdf.body(
    "Tesla Autopilot, Waymo, and Cruise use AI for self-driving capabilities. "
    "Waymo's vehicles have driven over 20 million miles on public roads. "
    "The autonomous vehicle market is projected to be worth $2.1 trillion by 2030."
)
pdf.sub_title("Education")
pdf.body(
    "AI tutoring systems like Khan Academy's Khanmigo personalize learning for each student. "
    "Automated grading systems save teachers an estimated 8 hours per week. "
    "Duolingo uses AI to adapt lessons based on user performance."
)

# ── Statistics ────────────────────────────────────────────────────────
pdf.add_page()
pdf.section_title("9. Key AI Statistics and Numbers (2024)")
pdf.ln(2)
pdf.stat_row("Global AI Market Size (2023):", "$142.3 billion")
pdf.stat_row("Projected AI Market Size (2030):", "$1.8 trillion")
pdf.stat_row("AI Market Growth Rate (CAGR):", "37.3%")
pdf.stat_row("ChatGPT monthly active users:", "180 million")
pdf.stat_row("GPT-4 parameters (estimated):", "1.8 trillion")
pdf.stat_row("Fortune 500 companies using AI:", "91%")
pdf.stat_row("Jobs AI may automate by 2030:", "300 million (Goldman Sachs)")
pdf.stat_row("Global AI investment in 2023:", "$91.9 billion")
pdf.stat_row("Countries with national AI strategy:", "60+")
pdf.stat_row("AI startups founded since 2020:", "Over 70,000")
pdf.stat_row("Claude context window:", "200,000 tokens")
pdf.stat_row("Energy to train GPT-3:", "1,287 MWh")
pdf.ln(4)

# ── Top Companies ─────────────────────────────────────────────────────
pdf.section_title("10. Top AI Companies and Products")
pdf.bullet([
    "OpenAI (USA) - GPT-4, ChatGPT, DALL-E, Whisper, Sora. Valuation: $80 billion.",
    "Anthropic (USA) - Claude 3 Haiku, Sonnet, Opus. Founded by ex-OpenAI researchers. Valuation: $18B.",
    "Google DeepMind (USA) - Gemini, AlphaFold, AlphaGo. Part of Alphabet.",
    "Meta AI (USA) - LLaMA 3, Segment Anything Model. Open-source focused.",
    "Microsoft (USA) - Azure OpenAI, Copilot. Integrated GPT-4 into all products.",
    "Nvidia (USA) - H100 GPU, CUDA, dominates AI hardware. Market cap: $2.2 trillion.",
    "Mistral AI (France) - Mistral 7B, Mixtral. Europe's leading AI startup. Valuation: $6 billion.",
    "Hugging Face (USA/France) - Open-source AI model hub with 500,000+ models.",
])

# ── Ethics ────────────────────────────────────────────────────────────
pdf.section_title("11. AI Ethics and Challenges")
pdf.bullet([
    "Bias and Fairness: AI can perpetuate societal biases present in training data.",
    "Privacy: AI systems require large data, raising concerns about personal data usage.",
    "Transparency: Many AI models are black boxes - their decision-making is not explainable.",
    "Job Displacement: Automation threatens workers in manufacturing, transport, and services.",
    "Misinformation: Generative AI can create convincing fake text, images, and deepfakes.",
    "Safety and Alignment: Ensuring AI systems behave as intended and remain under human control.",
    "Environmental Impact: Training large models consumes significant energy and water.",
])
pdf.body(
    "The EU AI Act (2024) is the world's first comprehensive AI law. It classifies AI systems "
    "by risk level and imposes strict requirements on high-risk applications. "
    "The US Executive Order on AI (2023) requires safety testing for powerful AI models."
)

# ── Future ────────────────────────────────────────────────────────────
pdf.section_title("12. Future of Artificial Intelligence")
pdf.bullet([
    "Multimodal AI: Models that understand and generate text, images, audio, and video together.",
    "AI Agents: Autonomous systems that plan, use tools, browse the web, and complete long tasks.",
    "Edge AI: Running AI models on devices instead of the cloud for privacy and speed.",
    "Neuromorphic Computing: Chips that mimic the human brain for more efficient AI processing.",
    "Quantum AI: Using quantum computers to accelerate AI training - potentially 100x faster.",
    "Human-AI Collaboration: AI as a co-pilot in medicine, science, engineering, and creative fields.",
    "AGI: Many researchers believe Artificial General Intelligence could arrive between 2030-2060.",
])
pdf.body(
    "According to a 2023 survey, 50% of AI researchers believe there is a 10% or greater chance "
    "that AI could severely limit human potential. This has driven increased focus on AI safety, "
    "with organizations like Anthropic, OpenAI, and DeepMind dedicating significant resources "
    "to alignment and interpretability research."
)

pdf.output("/Users/anjalikumari/Desktop/RAG chatbot/test_document.pdf")
print("PDF created successfully: test_document.pdf")
