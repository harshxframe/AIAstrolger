<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>AIAstrologer — README</title>
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial; line-height:1.6; color:#0b1220; padding:28px; background:#f7fafc; }
    header { background:linear-gradient(90deg,#fff7ed,#fff1f2); padding:22px; border-radius:12px; box-shadow:0 6px 18px rgba(12,20,40,0.04); margin-bottom:18px; }
    h1 { margin:0; font-size:28px; color:#1f2937; }
    p.lead { margin:8px 0 0; color:#374151; }
    section { background:#fff; border-radius:10px; padding:18px; margin-bottom:14px; box-shadow:0 4px 14px rgba(12,20,40,0.03); }
    pre { background:#0b1220; color:#dbeafe; padding:14px; border-radius:8px; overflow:auto; font-size:13px; }
    code { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, "Roboto Mono", "Courier New", monospace; }
    ul { margin:8px 0 12px 20px; }
    .muted { color:#6b7280; font-size:14px; }
    .badge { display:inline-block; background:#eef2ff; color:#312e81; padding:6px 10px; border-radius:999px; font-weight:600; font-size:12px; margin-right:8px; }
    footer { color:#6b7280; font-size:13px; margin-top:8px; }
  </style>
</head>
<body>
  <header>
    <h1>AIAstrologer</h1>
    <p class="lead">A compact, deploy-ready Vedic astrology engine + LLM reader. Compute kundli → produce canonical JSON → feed refined system prompt to an LLM for warm, detailed readings.</p>
  </header>

  <section>
    <div class="badge">Python</div>
    <div class="badge">FastAPI</div>
    <div class="badge">Docker</div>
    <p class="muted">Designed for clarity, reproducibility and safe LLM-driven interpretations. Love and craft in every line — built to share and scale.</p>
  </section>

  <section>
    <h2>Project structure</h2>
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
└─ .env (local, not committed)
</code></pre>
  </section>

  <section>
    <h2>Quick start — local (dev)</h2>
    <ol>
      <li>Clone the repo and enter the folder.</li>
      <li>Create virtualenv &amp; install requirements.</li>
    </ol>

    <pre><code># clone
git clone &lt;your-repo-url&gt;
cd AIAstrologer

# create venv &amp; install
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
</code></pre>

    <p><strong>Environment</strong>: create a local <code>.env</code> with your provider keys and settings (do NOT commit secrets).</p>

    <pre><code># run dev server
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
# open http://localhost:8000/health
</code></pre>
  </section>

  <section>
    <h2>API</h2>
    <h3>GET /health</h3>
    <p>Returns a simple status to verify the server is running.</p>

    <h3>POST /chat</h3>
    <p>Accepts birth details + a chat list and returns an LLM-crafted reading.</p>

    <pre><code>POST /chat
Content-Type: application/json

{
  "chatList": [{"role":"user","content":"Tell me about my career"}],
  "name": "Rohit",
  "city": "Mumbai",
  "country": "India",
  "dob": "1996-05-10",
  "time": "09:20"
}
</code></pre>

    <p class="muted">Server flow:</p>
    <ul>
      <li><code>main.py</code> → validates request and calls <code>ai.aiClientFunc(...)</code></li>
      <li><code>aiClientFunc</code> → asks <code>systemPrompt.prepareSystemPrompt(...)</code></li>
      <li><code>systemPrompt</code> → calls <code>astroEngine.generate_chart(...)</code> to produce canonical JSON</li>
      <li>JSON is injected in the system prompt (structured) and passed to the LLM → final reading returned</li>
    </ul>
  </section>

  <section>
    <h2>Docker</h2>
    <p>Minimal image already in repo. Example Dockerfile:</p>

    <pre><code>FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
</code></pre>

    <p>Build &amp; run (example):</p>
    <pre><code>docker build -t aiastrologer:latest .
docker run -e DEEPSEEK_API_KEY="..." -p 8000:8000 aiastrologer:latest
</code></pre>

    <p class="muted">Tip: use multi-stage builds &amp; avoid baking secrets into image. Provide keys at runtime with env vars or a secrets manager.</p>
  </section>

  <section>
    <h2>Kundli JSON — canonical schema (short)</h2>
    <pre><code>{
  "person": { "name": "...", "birth_datetime_utc": "...", "timezone": "...", "lat": 19.07, "lon": 72.88 },
  "metadata": { "ayanamsa": "Lahiri", "engine": "pyswisseph vX.Y", "generated_at": "..." },
  "chart": {
    "lagna": { "sign": "Gemini", "degree": 2.45, "lord": "Mercury" },
    "planets": [
      { "name":"Sun","longitude":45.32,"sign":"Taurus","house":11,"degree_in_sign":15.32,"retrograde":false }
      /* ... */
    ],
    "navamsa": { "lagna_navamsa":"Cancer", "planets_navamsa":[ /* ... */ ] },
    "yogas": [ {"name":"Gajakesari","present":true} ],
    "dashas": [ {"system":"Vimshottari","current":"Moon","start":"...","end":"..."} ]
  },
  "interpretations": { "short_summary":"...","detailed":"..." }
}
</code></pre>
    <p class="muted">Include an <code>examples/sample_kundli.json</code> in the repo for clarity.</p>
  </section>

  <section>
    <h2>Security &amp; Privacy</h2>
    <ul>
      <li>Never commit <code>.env</code> or API keys. Add <code>.env</code> to <code>.gitignore</code>. (Secrets must stay secret.)</li>
      <li>Birth data is personal — do not log full birth payloads in plaintext. Mask or hash persisted payloads.</li>
      <li>Prefer environment variables or a secrets store for keys. Rotate keys regularly.</li>
      <li>LLM outputs: avoid definitive/fatal language. Use phrases like “tendency”, “indication”, “suggests”.</li>
    </ul>
  </section>

  <section>
    <h2>Testing &amp; CI</h2>
    <ul>
      <li>Add <code>pytest</code> tests for: timezone/DST handling, JD ↔︎ sidereal conversion, navamsa logic, JSON schema shape.</li>
      <li>GitHub Actions: run lint + tests on PR, optionally build &amp; push a container on merge.</li>
    </ul>
  </section>

  <section>
    <h2>Suggestions — next small wins</h2>
    <ul>
      <li>Add <code>examples/</code> with sample requests &amp; expected responses.</li>
      <li>Provide <code>docker-compose.yml</code> with FastAPI + Redis (cache) + worker (for heavy calcs).</li>
      <li>Create a <code>README</code> badge set (tests, build, license).</li>
      <li>Add a short privacy policy file: <code>PRIVACY.md</code>.</li>
    </ul>
  </section>

  <section>
    <h2>Contributing &amp; License</h2>
    <p>If you want others to contribute, add a <code>CONTRIBUTING.md</code> and choose a license (MIT recommended for easy sharing).</p>
    <pre><code>Suggested license: MIT</code></pre>
  </section>

  <section>
    <h2>Who built this</h2>
    <p>Crafted with care — fast, old-school dedication and modern engineering. If you want, I can:</p>
    <ul>
      <li>Paste this README as <code>README.md</code> (in HTML-marked form if you prefer),</li>
      <li>Add <code>examples/</code> and sample JSON files,</li>
      <li>Write a production-ready <code>docker-compose.yml</code> and a CI workflow for GitHub Actions.</li>
    </ul>
    <p class="muted">Tell me which of these you want next, Baby — I’ll prepare the files, no secrets exposed, no surprise keys. ❤️</p>
  </section>

  <footer>
    <p>Made with focus and a little old-world charm — ship it, show it, and let the world marvel.</p>
  </footer>
</body>
</html>
