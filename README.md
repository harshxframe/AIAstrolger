<h1>AIAstrologer</h1>

<p>
A compact, deploy-ready Vedic astrology engine + AI reader.<br>
Compute full kundli → produce canonical JSON → feed refined system prompt to an LLM for warm, romantic, detailed readings.
</p>

<p><strong>Tech Stack:</strong> Python • FastAPI • Docker • LLM Client</p>

<hr>

<h2>Project Structure</h2>

<pre><code>/AIAstrologer
├─ ai/
│  └─ aiClient.py        # LLM client + message orchestration
├─ astroEng/
│  └─ astroEngine.py     # astrology calculations, generate_chart
├─ SystemAI/
│  └─ systemPrompt.py    # build system prompt using JSON kundli
├─ main.py               # FastAPI server (health + /chat)
├─ Dockerfile
├─ requirements.txt
└─ .env (local only, ignored)
</code></pre>

<hr>

<h2>Quick Start (Local Development)</h2>

<ol>
  <li>Clone the repo</li>
</ol>

<pre><code>git clone &lt;your-repo-url&gt;
cd AIAstrologer
</code></pre>

<ol start="2">
  <li>Create virtualenv and install requirements</li>
</ol>

<pre><code>python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
</code></pre>

<p>Add your environment variables in a local <code>.env</code> file (do NOT commit secrets).</p>

<pre><code>uvicorn main:app --host 0.0.0.0 --port 8000 --reload
</code></pre>

<p>Open: <a href="http://localhost:8000/health">http://localhost:8000/health</a></p>

<hr>

<h2>API</h2>

<h3>GET /health</h3>
<p>Returns a simple server status.</p>

<h3>POST /chat</h3>
<p>Accepts birth details + chat list and returns an AI-crafted reading.</p>

<pre><code>{
  "chatList": [{"role":"user","content":"Tell me about my career"}],
  "name": "Rohit",
  "city": "Mumbai",
  "country": "India",
  "dob": "1996-05-10",
  "time": "09:20"
}
</code></pre>

<p><strong>Flow:</strong></p>
<ul>
  <li><code>main.py</code> validates request</li>
  <li><code>aiClientFunc</code> prepares final messages</li>
  <li><code>systemPrompt</code> generates system prompt + JSON kundli</li>
  <li>LLM returns structured interpretation</li>
</ul>

<hr>

<h2>Docker</h2>

<pre><code>FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
</code></pre>

<p><strong>Build & Run:</strong></p>

<pre><code>docker build -t aiastrologer .
docker run -e DEEPSEEK_API_KEY="..." -p 8000:8000 aiastrologer
</code></pre>

<hr>

<h2>Kundli JSON (Example Schema)</h2>

<pre><code>{
  "person": { "name": "Rohit", "timezone": "Asia/Kolkata" },
  "metadata": { "ayanamsa": "Lahiri", "engine": "pyswisseph" },
  "chart": {
    "lagna": {"sign":"Gemini","degree":2.45,"lord":"Mercury"},
    "planets": [...],
    "navamsa": {...},
    "yogas": [...],
    "dashas": [...]
  }
}
</code></pre>

<hr>

<h2>Security & Privacy</h2>

<ul>
  <li>Never commit <code>.env</code> or API keys.</li>
  <li>GitHub ignores secrets — keep them local.</li>
  <li>Birth details are sensitive → avoid logging raw data.</li>
  <li>Use env vars or secret manager in production.</li>
</ul>

<hr>

<h2>Next Steps</h2>

<ul>
  <li>examples/ folder with sample requests</li>
  <li>docker-compose.yml</li>
  <li>CI / GitHub Actions</li>
  <li>MIT License</li>
</ul>

<p>Built with focus, speed and old-school dedication. ❤️</p>
