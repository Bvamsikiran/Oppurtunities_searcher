const user_input = "I am a junior computer science student at Stanford looking for a summer 2027 software engineering internship. I know React, Python, and Go.";

async function run() {
    const validJwt = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiAidGVzdF91c2VyIn0.signature";
    const res = await fetch("http://localhost:8000/ai/discover", {
        method: "POST",
        headers: { "Content-Type": "application/json", "Authorization": `Bearer ${validJwt}` },
        body: JSON.stringify({ user_input })
    });

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    
    while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        
        const chunk = decoder.decode(value);
        console.log("RECEIVED:", chunk);
    }
}

run().catch(console.error);
