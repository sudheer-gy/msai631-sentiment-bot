#!/usr/bin/env python3
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.
#
# Original file: Bot Framework Python Echo Bot sample (02.echo-bot)
# https://github.com/microsoft/BotBuilder-Samples/tree/main/samples/python/02.echo-bot
#
# Modified by Sudheer Godugu for MSAI-631 (AI for Human-Computer Interaction)
# to add Azure AI Language (Text Analytics) connection settings.

import os


class DefaultConfig:
    """Bot configuration."""

    PORT = 3978
    APP_ID = os.environ.get("MicrosoftAppId", "")
    APP_PASSWORD = os.environ.get("MicrosoftAppPassword", "")
    APP_TYPE = os.environ.get("MicrosoftAppType", "MultiTenant")
    APP_TENANTID = os.environ.get("MicrosoftAppTenantId", "")

    # --- MSAI-631 modification ---------------------------------------------
    # Connection settings for the Azure AI Language service used for
    # sentiment analysis. These values are intentionally read from
    # environment variables (rather than hard-coded) so that the API key
    # never appears in source control. Set them before running the bot:
    #
    #   Windows:  SET MicrosoftAIServiceEndpoint=https://<resource>.cognitiveservices.azure.com/
    #             SET MicrosoftAPIKey=<your key from Keys and Endpoint>
    #   Linux:    export MicrosoftAIServiceEndpoint=...
    #             export MicrosoftAPIKey=...
    # -----------------------------------------------------------------------
    ENDPOINT_URI = os.environ.get("MicrosoftAIServiceEndpoint", "")
    API_KEY = os.environ.get("MicrosoftAPIKey", "")
