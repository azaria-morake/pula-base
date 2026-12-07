# 90-Second Video Demo Walkthrough — Shot List & Voiceover
**Project:** Lemang (`pulaBase` AI Crop Profit Protection System)  
**Target Runtime:** `1:27` (~205 words — leaves a clean 3-second buffer under `1:30`)

---

## 30-Second Pre-Recording Setup (Do This Before Hitting Record)
1. **Servers running:** Backend on `:8002` and Frontend on `http://localhost:3002`.
2. **Stage a test photo/video on Desktop:** Put 1 clear leaf photo (or 8-second MP4 clip) directly in a `Desktop/demo/` folder so the file-picker opens cleanly without scrolling through personal folders *(or click the built-in sample pill for zero file-picker delay)*.
3. **Clean browser frame:** Open `http://localhost:3002/dashboard/learner`, set browser zoom to **`100%` or `110%`**, hide bookmarks (`Ctrl + Shift + B`), and press **`F11`** for clean full-screen video.
4. **Linux screen recorder:** Press `PrintScreen` -> switch to the **Video** icon (or use OBS / Loom with mic enabled) to record a crisp 1080p MP4.

---

## Second-by-Second Shot List & Voiceover

### Scene 1 — `0:00 – 0:12` (12s) | Opening into the Workspace
**[SCREEN ACTION]:** Start on the Farmer Workspace (`/dashboard/learner`), move cursor to **`Tools`** in the left sidebar, and click to open `/dashboard/learner/tools`.

> **VOICEOVER:**  
> "South African farmers lose millions of tonnes of produce every year to late disease detection and degraded soil. Here is how our **AI Crop Profit Protection System** stops those losses."

---

### Scene 2 — `0:12 – 0:25` (13s) | Farmer AI Tools Hub
**[SCREEN ACTION]:** Sweep cursor across the **4 Farm Intel KPI tiles** (`Total plot scans`, `Crop disease checks`, `Soil & compost checks`, `Plots needing action`), pause briefly on the two tool cards, then click **`Open Crop Doctor ->`**.

> **VOICEOVER:**  
> "Inside the **Tools Hub**, a farmer sees an instant rollup of plot scans and active alerts across two multimodal tools: the **Crop Disease Doctor** and the **Soil & Fertility Lab**."

---

### Scene 3 — `0:25 – 0:46` (21s) | Live Crop Media Upload (Photo or Video)
**[SCREEN ACTION]:** On **Crop Disease & Yield Doctor** (`/dashboard/learner/tools/crop-doctor`), select your leaf photo or short bed video (so the live preview appears in the left panel), confirm `Spinach / Swiss Chard` and `4 beds (16 m²)`, and click **`Analyse crop & yield impact`**.

> **VOICEOVER:**  
> "Let’s run a live crop check. From any basic smartphone, a farmer uploads a leaf photo or a short bed walkthrough video—compressed on-device to save mobile data—enters their crop and plot size, and taps **Analyse**. Our FastAPI backend processes the media in seconds using Gemini multimodal vision."

---

### Scene 4 — `0:46 – 1:05` (19s) | Action Plan & ZAR Profitability Guard
**[SCREEN ACTION]:** As the structured report loads, scroll smoothly down the right panel: highlight **Visual & Video Observations** -> **Productivity Action Plan** (hover over the cost badges) -> pause on the gold **Profitability & Hub Stall Impact** card.

> **VOICEOVER:**  
> "Instead of technical jargon, the farmer gets pinpointed visual observations, a step-by-step action plan ranked by urgency and Rand cost, and a **Profitability Guard**—showing Grade-A buyer quality at risk, post-harvest handling tips, and exact **Rand revenue protected** by acting today."

---

### Scene 5 — `1:05 – 1:20` (15s) | Soil Type & Fertility Lab
**[SCREEN ACTION]:** Click **`<- Back to Tools hub`** -> click **`Open Soil Lab`** (`/dashboard/learner/tools/soil-lab`). Show the 4 **Soil Profile** cards (`Texture`, `Drainage`, `Organic matter`, `Estimated pH`), the $\text{kg/m}^2$ amendment plan, and the green **Best-Suited High-Margin Crops** pills.

> **VOICEOVER:**  
> "Next, in the **Soil Lab**, farmers analyse topsoil photos, jar tests, or hand-squeeze videos to flag compaction and low organic matter, get exact compost and fertiliser rates per square metre, and match the highest-margin crops."

---

### Scene 6 — `1:20 – 1:27` (7s) | Scan History & Close
**[SCREEN ACTION]:** Click **`<- Back to Tools hub`** and scroll down to **Scan history & intel** showing saved `IMAGE` and `VIDEO` records across both tools. Hold cleanly for 2 seconds before stopping recording.

> **VOICEOVER:**  
> "Every photo and video scan saves into a longitudinal plot history—turning early field diagnostics into protected yields and higher farmer profit."

