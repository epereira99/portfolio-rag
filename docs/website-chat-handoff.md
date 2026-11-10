# Handoff: chat at the campfire (Checkpoint 6)

For the agent working in `portfolio-website`. Written 2026-11-10 from the `portfolio-rag` repo, which owns the API.
Don't change the RAG repo from the website session: if the API needs to change, tell Eduardo.

## Goal

Visitors can ask Eduardo's 3D character questions in the **"About me" campfire** (`/#about`, see `src/about/camp.ts`,
`src/about/Campfire.tsx`). The answers come from a RAG API that speaks as Eduardo, in the first person.

- The character's **answers appear as speech bubbles**, one sentence per bubble, like the story bubbles on the walk
  (`Story` in `src/ui/JourneyOverlay.tsx`; the campfire already imports `JourneyOverlay.module.css`).
  Same limits as the walk: at most 3 bubbles on screen, 2 on a phone.
- **Photos appear as thought bubbles** from the character (the images the answer cited).
- **Read-more links** open the matching project dialog with `openProject(slug)` from `src/ui/useOpenProject.ts`.
- **No question counter** anywhere. The API allows 5 questions per visitor a day; the 6th answer is a jokey
  "let's talk directly" message with contact details, which simply shows as bubbles like any other answer.
- Note in this repo's `AGENTS.md`: its Next.js has breaking changes vs. what models know; read
  `node_modules/next/dist/docs/` before writing code.

## API contract

Production: `POST https://eduardo-portfolio-rag.fly.dev/chat` · health: `GET /health` → `{"status": "ok"}`

Request (JSON):

```json
{ "question": "What did you do at Jordbruksverket?", "session_id": "3f1c…" }
```

- `question`: at most 500 characters (set `maxLength={500}` on the input).
- `session_id` (optional, at most 64 chars): a random id **per page visit** (`crypto.randomUUID()` kept in memory).
  No cookies, no localStorage. It only groups one visitor's questions in the traces.

Response: `text/event-stream` (Server-Sent Events), always in this order:

```
event: bubble
data: {"text": "At Jordbruksverket I worked on a computer-vision proof of concept."}

event: bubble
data: {"text": "It was a U-Net model that segments trees, bushes and rocks from aerial photos."}

event: links
data: [{"title": "Land analysis with U-Net segmentation", "url": "/?project=unet-segmentation"}]

event: images
data: [{"src": "/personal/football-fc-tadim-u19-trophy.webp", "alt": "Eduardo on the pitch holding…", "caption": "U19 champions, 2017/2018"}]

event: done
data: {}
```

- 1 to 3 `bubble` events, each one sentence, citation markers already removed.
- `links`: may be empty. URLs are always `/?project=<slug>`: call `openProject(slug)`, don't navigate.
- `images`: may be empty. `src` paths are files in this repo's `public/` (`public/personal/*.webp`). Always render `alt`.
- The whole answer is generated before streaming starts (about 1-2 s), so events arrive almost together.
  Show a "thinking" state while waiting; the thought bubble is a natural place for it.
- `EventSource` can't send a POST body: use `fetch` and read `response.body` with a reader, splitting on blank
  lines (`\n\n`), each block being `event: <name>\ndata: <json>`.

Errors (no event stream; show a friendly line from the character instead):

| Status | When |
|---|---|
| 400 | empty question after cleaning |
| 422 | question over 500 characters |
| 413 | request body over 4 KB |
| network / 5xx | API down. The API itself already turns LLM failures into a normal "my brain just lagged" answer. |

CORS: the production API only accepts `https://eduardo-pereira-dev.vercel.app`. **Vercel preview deployments use
other URLs and will be blocked**; ask Eduardo to add a preview origin to the API's `CORS_ORIGINS` secret if needed.

## Local development

Run the API locally from the RAG repo (uses Eduardo's dev keys in its `.env`; traces are tagged `development`):

```bash
cd ../portfolio-rag
CORS_ORIGINS='["http://localhost:3000"]' uv run uvicorn portfolio_rag.api:app --port 8080 --no-access-log
```

Then point the site at it with an env var such as `NEXT_PUBLIC_CHAT_API_URL=http://localhost:8080`
(production value: `https://eduardo-portfolio-rag.fly.dev`). Local testing uses up the same 5-a-day limit per IP
on the local server; restarting it resets the count. For automated tests, mock the API (e.g. Playwright `page.route`)
instead of calling it: every real call costs money and quota.

## Must-haves from the project brief

- A short notice near the chat: **"This is an AI assistant, answers may be imperfect. Questions may be logged to
  improve it."** (GDPR: questions are traced in Langfuse; no IP addresses are stored).
- **Suggested starter questions** (propose these to Eduardo, he decides): "What did you do at Jordbruksverket?",
  "Tell me about your thesis with Saab", "What football team do you support?", "What kind of role are you looking for?"
- Mobile-friendly; no new framework dependency.
- Accessible: labelled input, keyboard-usable, new bubbles announced with `aria-live="polite"`.

## Known API behaviour worth designing for

- Answers are always English; a non-English question gets "I only chat in English…" in English.
- Off-topic requests get a playful refusal; things Eduardo hasn't shared get a playful "contact me" with his email.
- Photos only come with answers that cite a section containing a photo; many answers have none.

## Exit criteria (Checkpoint 6)

Working on the live site, tested on mobile and desktop, and tried by 3 real people.
Report back to Eduardo with what you built and anything the API should change.
