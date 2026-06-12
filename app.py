#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
#
# Original file: Bot Framework Python Echo Bot sample (02.echo-bot)
# https://github.com/microsoft/BotBuilder-Samples/tree/main/samples/python/02.echo-bot
#
# Modified by Sudheer Godugu for MSAI-631 to construct a
# TextAnalyticsClient from the extended DefaultConfig and inject it
# into the bot.

import sys
import traceback
from datetime import datetime

from aiohttp import web
from aiohttp.web import Request, Response, json_response
from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential
from botbuilder.core import TurnContext
from botbuilder.core.integration import aiohttp_error_middleware
from botbuilder.integration.aiohttp import CloudAdapter, ConfigurationBotFrameworkAuthentication
from botbuilder.schema import Activity, ActivityTypes

from bot import SentimentBot
from config import DefaultConfig

CONFIG = DefaultConfig()

# Create adapter.
# See https://aka.ms/about-bot-adapter to learn more about how bots work.
ADAPTER = CloudAdapter(ConfigurationBotFrameworkAuthentication(CONFIG))


# Catch-all for errors.
async def on_error(context: TurnContext, error: Exception):
    # This check writes out errors to console log
    # NOTE: In production environment, you should consider logging this to
    # Azure Application Insights.
    print(f"\n [on_turn_error] unhandled error: {error}", file=sys.stderr)
    traceback.print_exc()

    # Send a message to the user
    await context.send_activity("The bot encountered an error or bug.")
    await context.send_activity(
        "To continue to run this bot, please fix the bot source code."
    )
    # Send a trace activity if we're talking to the Bot Framework Emulator
    if context.activity.channel_id == "emulator":
        # Create a trace activity that contains the error object
        trace_activity = Activity(
            label="TurnError",
            name="on_turn_error Trace",
            timestamp=datetime.utcnow(),
            type=ActivityTypes.trace,
            value=f"{error}",
            value_type="https://www.botframework.com/schemas/error",
        )
        # Send a trace activity, which will be displayed in Bot Framework Emulator
        await context.send_activity(trace_activity)


ADAPTER.on_turn_error = on_error

# --- MSAI-631 modification --------------------------------------------------
# Build the Azure AI Language client once at startup using the endpoint
# and key from config.py (which reads them from environment variables).
# Fail fast with a clear message if either value is missing - debugging a
# blank credential at request time is much more confusing.
# -----------------------------------------------------------------------------
if not CONFIG.ENDPOINT_URI or not CONFIG.API_KEY:
    print(
        "ERROR: MicrosoftAIServiceEndpoint and/or MicrosoftAPIKey are not "
        "set. Set both environment variables before starting the bot "
        "(see README.md).",
        file=sys.stderr,
    )
    sys.exit(1)

TEXT_ANALYTICS_CLIENT = TextAnalyticsClient(
    endpoint=CONFIG.ENDPOINT_URI,
    credential=AzureKeyCredential(CONFIG.API_KEY),
)

# Create the Bot
BOT = SentimentBot(TEXT_ANALYTICS_CLIENT)


# Listen for incoming requests on /api/messages
async def messages(req: Request) -> Response:
    return await ADAPTER.process(req, BOT)


APP = web.Application(middlewares=[aiohttp_error_middleware])
APP.router.add_post("/api/messages", messages)

if __name__ == "__main__":
    try:
        web.run_app(APP, host="localhost", port=CONFIG.PORT)
    except Exception as error:
        raise error
