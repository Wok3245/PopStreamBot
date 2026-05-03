"""
PopStreamBot — Bot Telegram officiel de l'app iOS PopStream
Gère le canal @PopStreamApp et redirige vers @PopStreamCommunity
"""

import os
import json
import logging
from pathlib import Path
from datetime import datetime

from telegram import Update, Poll
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from content import MESSAGES, POLL

# ─── Configuration ────────────────────────────────────────────────────────────

TOKEN         = os.environ.get("TOKEN")
CHANNEL_ID    = "@PopStreamApp"
COMMUNITY_LINK = "\n\n💬 Join the community → t.me/PopStreamCommunity"
STATE_FILE    = Path(__file__).parent / "state.json"

# ─── Logging ──────────────────────────────────────────────────────────────────

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ─── State (bienvenue envoyé une seule fois) ──────────────────────────────────

def load_state() -> dict:
    if STATE_FILE.exists():
        with open(STATE_FILE) as f:
            return json.load(f)
    return {"welcome_sent": False}


def save_state(state: dict) -> None:
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)

# ─── Helpers ──────────────────────────────────────────────────────────────────

async def send_to_channel(context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    """Envoie un message Markdown dans le canal officiel."""
    await context.bot.send_message(
        chat_id=CHANNEL_ID,
        text=text + COMMUNITY_LINK,
        parse_mode="Markdown",
        disable_web_page_preview=True,
    )

# ─── Commandes manuelles ──────────────────────────────────────────────────────

async def cmd_maj(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/maj [version] — Annonce une nouvelle version sur l'App Store."""
    version = " ".join(context.args) if context.args else "X.X"
    texte = MESSAGES["maj"].format(version=version)
    await send_to_channel(context, texte)
    await update.message.reply_text(f"✅ Mise à jour v{version} postée sur {CHANNEL_ID}")


async def cmd_nouveaute(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/nouveaute [texte] — Annonce une nouvelle fonctionnalité."""
    if not context.args:
        await update.message.reply_text("⚠️ Usage : /nouveaute [description]")
        return
    texte = MESSAGES["nouveaute"].format(texte=" ".join(context.args))
    await send_to_channel(context, texte)
    await update.message.reply_text(f"✅ Nouveauté postée sur {CHANNEL_ID}")


async def cmd_maintenance(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/maintenance — Avertissement de maintenance en cours."""
    await send_to_channel(context, MESSAGES["maintenance"])
    await update.message.reply_text(f"✅ Message de maintenance posté sur {CHANNEL_ID}")


async def cmd_sondage(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/sondage Question ? | Option 1 | Option 2 | Option 3"""
    if context.args:
        texte = " ".join(context.args)
        parties = [p.strip() for p in texte.split("|")]
        if len(parties) < 3:
            await update.message.reply_text(
                "⚠️ Format : /sondage Question ? | Option 1 | Option 2 | Option 3"
            )
            return
        question = parties[0]
        options  = parties[1:]
    else:
        question = POLL["question"]
        options  = POLL["options"]

    await context.bot.send_poll(
        chat_id=CHANNEL_ID,
        question=question,
        options=options,
        is_anonymous=True,
        type=Poll.REGULAR,
    )
    await update.message.reply_text(f"✅ Sondage posté sur {CHANNEL_ID}")


async def cmd_communaute(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/communaute — Met en avant le groupe communautaire."""
    await send_to_channel(context, MESSAGES["communaute"])
    await update.message.reply_text(f"✅ Message communauté posté sur {CHANNEL_ID}")


async def cmd_promo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/promo — Message promotionnel de l'app avec lien App Store."""
    await send_to_channel(context, MESSAGES["promo"])
    await update.message.reply_text(f"✅ Message promo posté sur {CHANNEL_ID}")


async def cmd_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/message [texte] — Poste un message libre dans le canal."""
    if not context.args:
        await update.message.reply_text("⚠️ Usage : /message [texte]")
        return
    await send_to_channel(context, " ".join(context.args))
    await update.message.reply_text(f"✅ Message posté sur {CHANNEL_ID}")


async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/status — Affiche l'état du bot et les prochains messages programmés."""
    scheduler: AsyncIOScheduler = context.bot_data.get("scheduler")
    lignes = ["🤖 *PopStreamBot — Status*\n"]

    if scheduler:
        jobs = scheduler.get_jobs()
        if jobs:
            lignes.append("📅 *Prochains messages automatiques :*")
            for job in jobs:
                next_run = job.next_run_time
                if next_run:
                    lignes.append(f"• `{job.name}` → {next_run.strftime('%d/%m/%Y à %H:%M')}")
        else:
            lignes.append("Aucun job schedulé.")
    else:
        lignes.append("Scheduler non disponible.")

    state = load_state()
    lignes.append(f"\n✅ Bienvenue envoyé : {'Oui' if state.get('welcome_sent') else 'Non'}")
    lignes.append(f"📡 Canal : {CHANNEL_ID}")

    await update.message.reply_text("\n".join(lignes), parse_mode="Markdown")


# ─── Messages automatiques ────────────────────────────────────────────────────

async def auto_bienvenue(bot) -> None:
    """Envoyé une seule fois — vérifie state.json pour ne pas répéter."""
    state = load_state()
    if state.get("welcome_sent"):
        logger.info("Bienvenue déjà envoyé — ignoré.")
        return

    await bot.send_message(
        chat_id=CHANNEL_ID,
        text=MESSAGES["welcome"] + COMMUNITY_LINK,
        parse_mode="Markdown",
        disable_web_page_preview=True,
    )
    state["welcome_sent"] = True
    save_state(state)
    logger.info("Message de bienvenue envoyé.")


async def auto_noter_app(bot) -> None:
    """Envoyé le 1er de chaque mois à 10h."""
    await bot.send_message(
        chat_id=CHANNEL_ID,
        text=MESSAGES["rate_app"] + COMMUNITY_LINK,
        parse_mode="Markdown",
        disable_web_page_preview=False,
    )
    logger.info("Message 'noter l'app' envoyé.")


# ─── Post-init : scheduler ────────────────────────────────────────────────────

async def post_init(app: Application) -> None:
    """Démarre le scheduler et envoie le bienvenue si nécessaire."""
    scheduler = AsyncIOScheduler(timezone="Europe/Paris")

    # 1er de chaque mois à 10h
    scheduler.add_job(
        auto_noter_app,
        trigger="cron",
        name="noter_app",
        day=1,
        hour=10,
        minute=0,
        args=[app.bot],
    )

    scheduler.start()
    app.bot_data["scheduler"] = scheduler
    logger.info("Scheduler démarré (notation app : 1er du mois à 10h).")

    # Bienvenue une seule fois
    try:
        await auto_bienvenue(app.bot)
    except Exception as e:
        logger.error(f"Erreur bienvenue : {e}")


# ─── Gestionnaire d'erreurs ───────────────────────────────────────────────────

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error(f"Erreur : {context.error}")
    if isinstance(update, Update) and update.message:
        await update.message.reply_text(f"❌ Erreur : {context.error}")


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    if not TOKEN:
        raise RuntimeError("La variable d'environnement TOKEN est manquante.")

    app = (
        Application.builder()
        .token(TOKEN)
        .post_init(post_init)
        .build()
    )

    app.add_error_handler(error_handler)

    app.add_handler(CommandHandler("maj",         cmd_maj))
    app.add_handler(CommandHandler("nouveaute",   cmd_nouveaute))
    app.add_handler(CommandHandler("maintenance", cmd_maintenance))
    app.add_handler(CommandHandler("sondage",     cmd_sondage))
    app.add_handler(CommandHandler("communaute",  cmd_communaute))
    app.add_handler(CommandHandler("promo",       cmd_promo))
    app.add_handler(CommandHandler("message",     cmd_message))
    app.add_handler(CommandHandler("status",      cmd_status))

    logger.info("PopStreamBot démarré — polling en cours...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
