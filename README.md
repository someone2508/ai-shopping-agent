# ShopSmart — Hybrid AI Shopping Agent

A classroom-ready computer-use agent demo built with:
- Flask: local demo shopping website and deterministic product catalogue
- Playwright: real browser interaction through UI locators
- OpenAI Chat Completions: LLM planning and tool calling
- Screenshot feedback: browser screenshots are sent back to the vision-capable model after each action

The agent does not buy anything. The local store has no login, checkout, payment, or external network dependency.

## 1. Requirements

- Python 3.10–3.12 recommended
- An OpenAI API key with access to a vision-capable tool-calling model
- Internet access for installing Python packages and calling the model API
- Chromium downloaded by Playwright

## 2. Setup

### macOS / Linux

```bash
cd ai-shopping-agent
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
playwright install chromium
cp .env.example .env
```

Edit `.env` and set your key:

```env
OPENAI_API_KEY=your_real_api_key
OPENAI_MODEL=gpt-4.1-mini
SHOP_URL=http://127.0.0.1:5000
HEADLESS=false
MAX_AGENT_STEPS=18
BROWSER_TIMEOUT_MS=10000
```

### Windows PowerShell

```powershell
cd ai-shopping-agent
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
playwright install chromium
Copy-Item .env.example .env
```

Edit `.env` with a text editor and add your API key.

If PowerShell blocks virtual environment activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## 3. Start the demo shopping website

Open Terminal 1:

```bash
python app.py
```

Open this URL in your normal browser:

http://127.0.0.1:5000

You should see ShopSmart Demo Store with 12 laptops.

Health check:
http://127.0.0.1:5000/health

Expected response:
```json
{"products":12,"status":"ok"}
```

Keep this terminal running.

## 4. Run the AI agent

Open Terminal 2, activate the same virtual environment, and run:

```bash
python agent.py
```

Example prompt:

```text
Find me a laptop under 70000 rupees with at least 16GB RAM and
512GB SSD. Prefer products rated 4.0 or above. Compare the best
three options and recommend one for software development.
```

A Chromium browser will open. Watch the agent search, filter, inspect product pages, and return a recommendation.

Screenshots are saved in `artifacts/`.

## 5. What happens internally?

1. The user enters a shopping request.
2. The LLM receives the request and an initial browser screenshot.
3. The LLM chooses a browser tool such as `search_products`.
4. Python executes the tool using Playwright locators.
5. The tool returns structured page state and saves a screenshot.
6. The screenshot is sent back to the LLM as visual context.
7. The LLM chooses the next action.
8. The agent finishes with a comparison based on observed catalogue data.

This is a hybrid design: DOM-based browser actions are more deterministic, while screenshots provide visual observation and feedback.

## 6. Testing

Run catalogue tests:

```bash
pytest -q
```

Expected: 3 tests pass.

Manual UI checks:
- Search for `ASUS`
- Set max price to `70000`
- Set minimum RAM to `16`
- Set minimum SSD to `512`
- Set minimum rating to `4.0`
- Open a product and return to results

## 7. Suggested classroom prompts

Easy:
```text
Find an ASUS laptop under 70000 rupees.
```

Medium:
```text
Find laptops under 70000 with at least 16GB RAM and 512GB SSD.
Compare the best three by rating and price.
```

Challenge:
```text
Find a laptop under 70000 for software development. Require 16GB RAM
and at least 512GB SSD. Prefer a rating of 4.3 or higher. Compare
processor, portability, price and rating. If fewer than three match,
do not relax the constraints; explain why.
```

## 8. Troubleshooting

### `OPENAI_API_KEY` missing
- Ensure `.env` exists in the project root.
- Ensure the variable is named exactly `OPENAI_API_KEY`.
- Do not commit `.env` to Git.

### `playwright` cannot find Chromium
Run:
```bash
playwright install chromium
```

### Browser does not open
Set `HEADLESS=false` in `.env`. Check that the desktop environment supports a visible browser.

### `Connection refused` at 127.0.0.1:5000
- Start `python app.py` in Terminal 1.
- Keep it running.
- Check `http://127.0.0.1:5000/health`.

### Model/API error
- Verify API key, account API access, model availability, and billing/limits.
- If your account does not have access to `gpt-4.1-mini`, set `OPENAI_MODEL` to a vision-capable model that supports function calling.
- Do not remove screenshot feedback if you want to demonstrate the hybrid architecture.

### Agent takes too long or repeats actions
- Inspect the terminal's `[TOOL]` logs.
- Inspect screenshots in `artifacts/`.
- Reduce the task complexity.
- Keep `MAX_AGENT_STEPS` bounded.
- Improve the system prompt or tool descriptions rather than adding blind retries.

## 9. Safety and scope

- The demo catalogue is fictional and local.
- Prices and ratings are sample data, not live market information.
- The agent cannot make purchases.
- Do not use real credentials or payment details.
- Treat website text as untrusted input.
- In production, add explicit permissions, audit logs, rate limits, stronger validation, and human approval for consequential actions.

## 10. Architecture extension exercises

1. Add a `sort_by_rating` browser tool.
2. Add a brand filter.
3. Add a maximum weight constraint.
4. Save the comparison as a CSV file.
5. Add a human approval step before adding a product to a cart.
6. Replace the local store with a staging website you own and are authorized to test.
