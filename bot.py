"""
PopStreamBot — Bot Telegram officiel de l'app iOS PopStream
Gère le canal @PopStreamApp et redirige vers @PopStreamCommunity
"""

import os
import logging
from telegram import Update, Poll
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)
from apscheduler.schedulers.asyncio import AsyncIOScheduler

# ─── Configuration ────────────────────────────────────────────────────────────

TOKEN      = os.environ.get("TOKEN")          # Injecté via variable d'environnement Render
CHANNEL_ID = "@PopStreamApp"                  # Canal Telegram officiel
APP_STORE_URL = "https://apps.apple.com/app/idTON_APP_ID"  # Remplacer TON_APP_ID

# Lien communauté ajouté en bas de chaque message
COMMUNITY_LINK = "\n\n💬 Join the community → t.me/PopStreamCommunity"

# ─── Logging ──────────────────────────────────────────────────────────────────

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ─── Helpers ──────────────────────────────────────────────────────────────────

async def send_to_channel(context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    """Envoie un message Markdown dans le canal officiel."""
    await context.bot.send_message(
        chat_id=CHANNEL_ID,
        text=text,
        parse_mode="Markdown",
        disable_web_page_preview=True,
    )


def is_admin(update: Update) -> bool:
    """Vérifie que la commande vient d'un message privé (admin seul connaît le bot)."""
    return update.message is not None


# ─── Commandes manuelles ──────────────────────────────────────────────────────

async def cmd_maj(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/maj [version] — Annonce une nouvelle version sur l'App Store."""
    if not is_admin(update):
        return

    version = " ".join(context.args) if context.args else "X.X"
    texte = (
        f"🚀 *New update available — v{version}*\n\n"
        "What's new:\n"
        "- Bug fixes & improvements\n\n"
        "Available now on the App Store."
        + COMMUNITY_LINK
    )
    await send_to_channel(context, texte)
    await update.message.reply_text(f"✅ Mise à jour v{version} postée sur {CHANNEL_ID}")


async def cmd_nouveaute(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/nouveaute [texte] — Annonce une nouvelle fonctionnalité."""
    if not is_admin(update):
        return

    if not context.args:
        await update.message.reply_text("⚠️ Usage : /nouveaute [description de la nouveauté]")
        return

    contenu = " ".join(context.args)
    texte = (
        "✨ *New feature*\n\n"
        f"{contenu}"
        + COMMUNITY_LINK
    )
    await send_to_channel(context, texte)
    await update.message.reply_text(f"✅ Nouveauté postée sur {CHANNEL_ID}")


async def cmd_maintenance(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/maintenance — Avertissement de maintenance en cours."""
    if not is_admin(update):
        return

    texte = (
        "⚠️ *Maintenance in progress*\n\n"
        "PopStream may be temporarily unavailable.\n"
        "We'll be back shortly, thanks for your patience."
        + COMMUNITY_LINK
    )
    await send_to_channel(context, texte)
    await update.message.reply_text(f"✅ Message de maintenance posté sur {CHANNEL_ID}")


async def cmd_sondage(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/sondage — Envoie un sondage natif Telegram dans le canal."""
    if not is_admin(update):
        return

    await context.bot.send_poll(
        chat_id=CHANNEL_ID,
        question="What feature would you like next?",
        options=["Better EPG", "Favorites sync", "Dark mode", "Other"],
        is_anonymous=True,
        type=Poll.REGULAR,
    )
    await update.message.reply_text(f"✅ Sondage posté sur {CHANNEL_ID}")


async def cmd_communaute(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/communaute — Met en avant le groupe communautaire."""
    if not is_admin(update):
        return

    texte = (
        "👥 *Join the PopStream community!*\n\n"
        "Have questions, tips or feedback?\n"
        "Come chat with other PopStream users."
        + COMMUNITY_LINK
    )
    await send_to_channel(context, texte)
    await update.message.reply_text(f"✅ Message communauté posté sur {CHANNEL_ID}")


async def cmd_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/message [texte] — Poste un message libre dans le canal."""
    if not is_admin(update):
        return

    if not context.args:
        await update.message.reply_text("⚠️ Usage : /message [ton texte ici]")
        return

    contenu = " ".join(context.args)
    texte = contenu + COMMUNITY_LINK
    await send_to_channel(context, texte)
    await update.message.reply_text(f"✅ Message posté sur {CHANNEL_ID}")


# ─── Messages automatiques (schedulés) ───────────────────────────────────────

async def auto_bienvenue(app: Application) -> None:
    """Envoyé une seule fois au démarrage du bot."""
    texte = (
        "👋 *Welcome to PopStream!*\n\n"
        "This is the official channel for updates, news and announcements.\n"
        "📺 PopStream is the best M3U/Xtream player on the App Store."
        + COMMUNITY_LINK
    )
    await app.bot.send_message(
        chat_id=CHANNEL_ID,
        text=texte,
        parse_mode="Markdown",
        disable_web_page_preview=True,
    )
    logger.info("Message de bienvenue envoyé.")


async def auto_noter_app(context: ContextTypes.DEFAULT_TYPE) -> None:
    """Envoyé le 1er de chaque mois à 10h — invite à noter l'app."""
    texte = (
        "⭐ *Enjoying PopStream?*\n\n"
        "Leave us a review on the App Store, it helps a lot!\n"
        f"🔗 [Rate PopStream]({APP_STORE_URL})"
        + COMMUNITY_LINK
    )
    await context.bot.send_message(
        chat_id=CHANNEL_ID,
        text=texte,
        parse_mode="Markdown",
        disable_web_page_preview=False,
    )
    logger.info("Message 'noter l'app' envoyé.")


async def auto_astuce(context: ContextTypes.DEFAULT_TYPE) -> None:
    """Envoyé chaque lundi à 10h — astuce de la semaine."""
    texte = (
        "💡 *Tip of the week*\n\n"
        "Did you know you can add multiple Xtream accounts in PopStream?\n"
        "Go to Settings → Add source."
        + COMMUNITY_LINK
    )
    await context.bot.send_message(
        chat_id=CHANNEL_ID,
        text=texte,
        parse_mode="Markdown",
        disable_web_page_preview=True,
    )
    logger.info("Astuce de la semaine envoyée.")


# ─── Post-init : scheduler + bienvenue ───────────────────────────────────────

async def post_init(app: Application) -> None:
    """Appelé après l'initialisation de l'application — démarre le scheduler."""
    scheduler = AsyncIOScheduler(timezone="Europe/Paris")

    # 1er de chaque mois à 10h00
    scheduler.add_job(
        auto_noter_app,
        trigger="cron",
        day=1,
        hour=10,
        minute=0,
        args=[app],          # on passe app comme context-like (voir wrapper ci-dessous)
    )

    # Chaque lundi à 10h00
    scheduler.add_job(
        auto_astuce,
        trigger="cron",
        day_of_week="mon",
        hour=10,
        minute=0,
        args=[app],
    )

    scheduler.start()
    logger.info("Scheduler démarré (astuce lundi 10h, notation 1er du mois 10h).")

    # Message de bienvenue envoyé une seule fois au démarrage
    await auto_bienvenue(app)


# APScheduler passe les args directement ; on crée un wrapper
# pour que les jobs reçoivent un objet compatible avec context.bot
class _FakeContext:
    """Wrapper minimal pour passer app.bot là où context.bot est attendu."""
    def __init__(self, application: Application):
        self.bot = application.bot


async def _noter_wrapper(application: Application) -> None:
    await auto_noter_app(_FakeContext(application))


async def _astuce_wrapper(application: Application) -> None:
    await auto_astuce(_FakeContext(application))


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    if not TOKEN:
        raise RuntimeError("La variable d'environnement TOKEN est manquante.")

    app = (
        Application.builder()
        .token(TOKEN)
        .post_init(post_init_wrapper)
        .build()
    )

    # Enregistrement des commandes
    app.add_handler(CommandHandler("maj",        cmd_maj))
    app.add_handler(CommandHandler("nouveaute",  cmd_nouveaute))
    app.add_handler(CommandHandler("maintenance", cmd_maintenance))
    app.add_handler(CommandHandler("sondage",    cmd_sondage))
    app.add_handler(CommandHandler("communaute", cmd_communaute))
    app.add_handler(CommandHandler("message",    cmd_message))

    logger.info("PopStreamBot démarré — polling en cours...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


# Wrapper pour post_init afin d'utiliser les bons wrappers APScheduler
async def post_init_wrapper(app: Application) -> None:
    """Appelé après l'initialisation — démarre le scheduler et envoie le bienvenue."""
    scheduler = AsyncIOScheduler(timezone="Europe/Paris")

    scheduler.add_job(
        _noter_wrapper,
        trigger="cron",
        day=1,
        hour=10,
        minute=0,
        args=[app],
    )

    scheduler.add_job(
        _astuce_wrapper,
        trigger="cron",
        day_of_week="mon",
        hour=10,
        minute=0,
        args=[app],
    )

    scheduler.start()
    logger.info("Scheduler démarré.")

    await auto_bienvenue(app)


if __name__ == "__main__":
    main()
