"""Cloudflare Turnstile. It is off until both keys are set, so nobody is locked out by a deploy."""
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

VERIFY_URL = 'https://challenges.cloudflare.com/turnstile/v0/siteverify'
FAILED_MESSAGE = 'Please complete the security check and try again.'


def enabled():
    return bool(settings.TURNSTILE_SITE_KEY and settings.TURNSTILE_SECRET_KEY)


def passed(request):
    if not enabled():
        return True
    token = request.POST.get('cf-turnstile-response', '')
    if not token:
        return False
    try:
        response = requests.post(
            VERIFY_URL,
            data={'secret': settings.TURNSTILE_SECRET_KEY, 'response': token},
            timeout=10,
        )
        result = response.json()
    except (requests.RequestException, ValueError):
        logger.exception('Turnstile verification could not be reached')
        return False
    if not result.get('success'):
        logger.warning('Turnstile rejected a request: %s', result.get('error-codes'))
        return False
    return True


def context(request):
    return {'turnstile_site_key': settings.TURNSTILE_SITE_KEY if enabled() else ''}
