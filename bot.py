#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
#
# Original file: Bot Framework Python Echo Bot sample (02.echo-bot)
# https://github.com/microsoft/BotBuilder-Samples/tree/main/samples/python/02.echo-bot
#
# Modified by Sudheer Godugu for MSAI-631 to call the Azure AI Language
# service and reply with sentiment analysis instead of a plain echo.

from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.exceptions import AzureError
from botbuilder.core import ActivityHandler, TurnContext
from botbuilder.schema import ChannelAccount

# Phrases returned per sentiment label, so the bot feels conversational
# rather than just dumping raw scores back at the user.
SENTIMENT_REPLIES = {
    "positive": "That sounds great! I'm picking up a positive tone.",
    "negative": "I'm sorry to hear that. That message reads as negative.",
    "neutral": "Got it. That message reads as fairly neutral.",
    "mixed": "Interesting - I'm picking up a mix of feelings in that one.",
}

HELP_TEXT = (
    "Here's what I can do:\n\n"
    "- Type any sentence and I'll analyze its sentiment using "
    "Azure AI Language (positive, negative, neutral, or mixed) "
    "and show you the confidence scores.\n"
    "- Type 'help' or 'capabilities' to see this list again.\n"
    "- Type 'hello' or 'hi' for a greeting.\n\n"
    "Tip: try a clearly happy sentence and a clearly unhappy one "
    "and compare the scores!"
)


class SentimentBot(ActivityHandler):
    """An echo bot upgraded to reply with Azure AI sentiment analysis."""

    def __init__(self, text_analytics_client: TextAnalyticsClient):
        # The client is created once in app.py and injected here, so we
        # don't pay the cost of building a new client on every message.
        self._client = text_analytics_client

    async def on_members_added_activity(
        self, members_added: [ChannelAccount], turn_context: TurnContext
    ):
        for member in members_added:
            if member.id != turn_context.activity.recipient.id:
                await turn_context.send_activity(
                    "Hello! I'm a sentiment analysis bot. Send me any "
                    "message and I'll tell you how it feels. Type 'help' "
                    "to see everything I can do."
                )

    async def on_message_activity(self, turn_context: TurnContext):
        raw_text = turn_context.activity.text

        # --- Malformed / empty input handling ---------------------------
        # Attachments, stickers, or whitespace-only messages arrive with
        # no usable text. Sending an empty document to the Language
        # service raises an InvalidDocument error, so we catch it here.
        if raw_text is None or not raw_text.strip():
            await turn_context.send_activity(
                "I didn't catch any text in that message. Please send me "
                "a sentence to analyze, or type 'help' for my capabilities."
            )
            return

        text = raw_text.strip()
        lowered = text.lower()

        # --- Simple command handling -------------------------------------
        if lowered in ("help", "capabilities", "what can you do",
                       "what can you do?"):
            await turn_context.send_activity(HELP_TEXT)
            return

        if lowered in ("hello", "hi", "hey"):
            await turn_context.send_activity(
                "Hi there! Send me a sentence and I'll analyze its "
                "sentiment, or type 'help' to see my capabilities."
            )
            return

        # --- Sentiment analysis via Azure AI Language --------------------
        try:
            response = self._client.analyze_sentiment(documents=[text])
            result = response[0]

            if result.is_error:
                # The service accepted the request but rejected the
                # document (e.g., unsupported content). Fail gracefully.
                await turn_context.send_activity(
                    "Hmm, I couldn't analyze that one "
                    f"({result.error.code}). Try rephrasing it as a "
                    "normal sentence."
                )
                return

            reply = SENTIMENT_REPLIES.get(
                result.sentiment,
                f"Sentiment detected: {result.sentiment}.",
            )
            scores = result.confidence_scores
            details = (
                f"\n\nConfidence - positive: {scores.positive:.2f}, "
                f"neutral: {scores.neutral:.2f}, "
                f"negative: {scores.negative:.2f}"
            )
            await turn_context.send_activity(reply + details)

        except AzureError as ex:
            # Network problems, bad credentials, or quota exhaustion on
            # the free (F0) tier all surface here. The bot should stay
            # up and explain itself instead of crashing the turn.
            await turn_context.send_activity(
                "I'm having trouble reaching the sentiment service right "
                "now. Please check the service configuration and try "
                f"again. (Details: {type(ex).__name__})"
            )
