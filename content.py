"""
content.py — Tout le contenu éditable du bot PopStream
Modifie ce fichier pour changer les messages sans toucher bot.py
"""

# ─── Lien App Store ────────────────────────────────────────────────────────────
# Remplace TON_APP_ID par l'ID numérique de ton app (ex: id6450123456)
APP_STORE_URL = "https://apps.apple.com/app/idTON_APP_ID"

# ─── Sondage ───────────────────────────────────────────────────────────────────
POLL = {
    "question": "What feature would you like next?",
    "options": ["Better EPG", "Favorites sync", "Dark mode", "Other"],
}

# ─── Templates de messages ─────────────────────────────────────────────────────
# Utilise le format Markdown Telegram :
#   *texte* = gras   _texte_ = italique   [label](url) = lien

MESSAGES = {

    "welcome": (
        "👋 *Welcome to PopStream!*\n\n"
        "This is the official channel for updates, news and announcements.\n"
        "📺 PopStream is the best M3U/Xtream player on the App Store."
    ),

    "maj": (
        "🚀 *New update available — v{version}*\n\n"
        "What's new:\n"
        "- Bug fixes & improvements\n\n"
        "Available now on the App Store."
    ),

    "nouveaute": (
        "✨ *New feature*\n\n"
        "{texte}"
    ),

    "maintenance": (
        "⚠️ *Maintenance in progress*\n\n"
        "PopStream may be temporarily unavailable.\n"
        "We'll be back shortly, thanks for your patience."
    ),

    "communaute": (
        "👥 *Join the PopStream community!*\n\n"
        "Have questions, tips or feedback?\n"
        "Come chat with other PopStream users."
    ),

    "promo": (
        "📺 *PopStream — The best IPTV player for iOS*\n\n"
        "• M3U & Xtream Codes support\n"
        "• Built-in EPG guide\n"
        "• AirPlay support\n"
        "• Clean & fast interface\n\n"
        f"🔗 [Download on the App Store]({APP_STORE_URL})"
    ),

    "rate_app": (
        "⭐ *Enjoying PopStream?*\n\n"
        "Leave us a review on the App Store, it helps a lot!\n"
        f"🔗 [Rate PopStream]({APP_STORE_URL})"
    ),
}
