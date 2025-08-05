import requests
from django.conf import settings

def kick_user_from_group(group_id, user_id):
    url = f"https://api.line.me/v2/bot/group/{group_id}/member/{user_id}/leave"
    headers = {
        "Authorization": f"Bearer {settings.LINE_CHANNEL_ACCESS_TOKEN}"
    }
    response = requests.post(url, headers=headers)
    return response.status_code
