import json
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from django.conf import settings
from bot.commands import handle_admin_command, handle_user_command
from groupguard.models import BlacklistUser

@csrf_exempt
def webhook(request):
    body = json.loads(request.body.decode('utf-8'))
    events = body.get("events", [])

    for event in events:
        user_id = event["source"].get("userId")
        message_text = event["message"]["text"]

        if BlacklistUser.objects.filter(line_user_id=user_id).exists():
            return HttpResponse("Blocked user.")

        if user_id == settings.LINE_ADMIN_USER_ID:
            return HttpResponse(handle_admin_command(message_text))
        else:
            return HttpResponse(handle_user_command(user_id, message_text))

    return HttpResponse("OK")
