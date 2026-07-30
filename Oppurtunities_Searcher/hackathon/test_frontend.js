const user_input = "I am a Computer Science senior graduating in 2026. I have a strong background in Python and Machine Learning, and I built an open-source LLM wrapper project on GitHub. I'm looking for internships or fellowships in AI. I don't have a formal portfolio website yet.";

const opportunities = [
  {
    id: "opp-1",
    title: "Generative AI Research Intern",
    organization: "OpenAI",
    category: "Internship",
    deadline: "2026-08-15",
    priority: "High",
    requirements: "Current university student. Python proficiency. Understanding of transformers.",
    documents_needed: "Resume, Cover Letter, GitHub Portfolio"
  }
];

async function run() {
    const res = await fetch("http://localhost:8000/ai/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json", "Authorization": "Bearer TEST" },
        body: JSON.stringify({ user_input, opportunities })
    });
    const data = await res.json();
    console.log(JSON.stringify(data.matches[0], null, 2));
}

run().catch(console.error);
