# Sentiment Analysis Chatbot (MSAI-631 Project)

A traditional Bot Framework chatbot integrated with **Azure AI Language**
(formerly Azure Cognitive Services) to perform sentiment analysis on user
messages.

Author: Sudheer Godugu
Course: MSAI-631 — Artificial Intelligence for Human-Computer Interaction
University of the Cumberlands

## Provenance

The starting point for this project is Microsoft's **Echo Bot** Python
sample (`samples/python/02.echo-bot`) from the official
[BotBuilder-Samples](https://github.com/microsoft/BotBuilder-Samples)
repository, as used in the Topic 5 "Prototype Simple Traditional Chatbot"
assignment. The sample was copied so it could be extended with a call to
the Azure AI Language sentiment analysis API without modifying the
original assignment submission. Files modified from the original sample:

| File | Change |
|------|--------|
| `config.py` | Added `ENDPOINT_URI` and `API_KEY` settings read from environment variables |
| `app.py` | Builds a `TextAnalyticsClient` at startup and injects it into the bot; fails fast if configuration is missing |
| `bot.py` | Replaced the echo logic with sentiment analysis, a capabilities list, greeting handling, and malformed-input handling |

## What the bot can do

- Analyzes the sentiment of any message (positive / negative / neutral /
  mixed) using Azure AI Language and replies with a friendly phrase plus
  the confidence scores.
- Lists its capabilities when you type `help` or `capabilities`.
- Greets users when they join and when they say `hello` / `hi`.
- Handles malformed input: empty messages, attachments with no text, and
  service errors all produce a graceful reply instead of a crash.

## Prerequisites

- Python 3.9+
- An Azure account (free student tier works) with an **Azure AI Language**
  resource created. Copy the endpoint and one key from the resource's
  *Keys and Endpoint* page.
- [Bot Framework Emulator](https://github.com/microsoft/BotFramework-Emulator)
  for local testing.

## Setup

```bash
pip install -r requirements.txt
```

Set the two environment variables (never hard-code the key):

```bash
# Windows (cmd)
SET MicrosoftAIServiceEndpoint=https://<your-resource>.cognitiveservices.azure.com/
SET MicrosoftAPIKey=<your-key>

# macOS / Linux
export MicrosoftAIServiceEndpoint=https://<your-resource>.cognitiveservices.azure.com/
export MicrosoftAPIKey=<your-key>
```

## Run

```bash
python app.py
```

The bot listens on `http://localhost:3978/api/messages`. Open the Bot
Framework Emulator, choose *Open Bot*, and enter that URL (leave the App
ID and password blank for local testing).

## Example interaction

```
You:  I absolutely love this class!
Bot:  That sounds great! I'm picking up a positive tone.
      Confidence - positive: 1.00, neutral: 0.00, negative: 0.00

You:  help
Bot:  Here's what I can do: ...
```

## Notes

- The free (F0) tier of Azure AI Language allows 5,000 text records per
  month, which is more than enough for development and testing.
- The API key is intentionally read from the environment so that it never
  lands in source control.
