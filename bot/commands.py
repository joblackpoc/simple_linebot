from groupguard.models import GroupSettings, BlacklistUser, BlacklistWord
from bot.utils import kick_user_from_group
from django.conf import settings

def handle_admin_command(text):
    if text.startswith("/setpassword "):
        pw = text.split(" ", 1)[1]
        GroupSettings.objects.update_or_create(group_id="default", defaults={"join_password": pw})
        return "✅ Group password updated."

    elif text.startswith("/blacklistuser "):
        uid = text.split(" ", 1)[1]
        BlacklistUser.objects.get_or_create(line_user_id=uid)
        return "✅ User blacklisted."

    elif text.startswith("/blacklistword "):
        word = text.split(" ", 1)[1]
        BlacklistWord.objects.get_or_create(word=word)
        return "✅ Word blacklisted."

    return "❓ Unknown admin command."


def handle_user_command(user_id, text):
    # Check for blacklisted word
    if any(w.word in text.lower() for w in BlacklistWord.objects.all()):
        kick_user_from_group("YOUR_GROUP_ID", user_id)
        return "🚫 You’ve been removed for using a banned word."

    try:
        setting = GroupSettings.objects.get(group_id="default")
        if text.strip() == setting.join_password:
            return "✅ Access granted."
        else:
            kick_user_from_group("YOUR_GROUP_ID", user_id)
            return "❌ Wrong password. You’ve been removed."
    except GroupSettings.DoesNotExist:
        return "🚫 Group password not set. Please contact admin."
