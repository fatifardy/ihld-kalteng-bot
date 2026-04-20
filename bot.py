import os
import logging
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# ===== KONFIGURASI =====
BOT_TOKEN = os.environ.get("BOT_TOKEN")
SHEET_ID = "198oT0zW4OORp7t-nwz-DfF7bN1bNoLbMJuA0IXM39dQ"
SHEET_NAME = "IHLD KALTENG"

logging.basicConfig(level=logging.INFO)

def get_sheet_data():
    """Ambil semua data dari Google Sheet via CSV export"""
    url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={SHEET_NAME.replace(' ', '%20')}"
    response = requests.get(url)
    lines = response.text.strip().split("\n")
    
    import csv
    reader = csv.reader(lines)
    rows = list(reader)
    
    if len(rows) < 2:
        return [], []
    
    headers = [h.strip().strip('"') for h in rows[0]]
    data = []
    for row in rows[1:]:
        cleaned = [cell.strip().strip('"') for cell in row]
        if any(cleaned):  # skip baris kosong
            data.append(dict(zip(headers, cleaned)))
    
    return headers, data

def cari_data(keyword_col, keyword_value, data):
    """Cari baris yang cocok dengan keyword"""
    hasil = []
    for row in data:
        nilai = row.get(keyword_col, "")
        if keyword_value.lower() in nilai.lower():
            hasil.append(row)
    return hasil

def format_hasil(rows):
    """Format hasil pencarian jadi pesan Telegram"""
    if not rows:
        return "❌ Data tidak ditemukan."
    
    pesan = ""
    for i, row in enumerate(rows[:5]):  # max 5 hasil
        pesan += f"🗂️ *HASIL {i+1}*\n"
        pesan += f"━━━━━━━━━━━━━━━\n"
        
        # STATUS
        pesan += f"📋 *STATUS*\n"
        pesan += f"├ ID iHLD : `{row.get('ID iHLD', '-')}`\n"
        pesan += f"├ Nama Proyek : {row.get('Nama Proyek', '-')}\n"
        pesan += f"├ Status Order : {row.get('Status Order', '-')}\n"
        pesan += f"└ Status Go Live : {row.get('Status Go Live', '-')}\n\n"
        
        # DETAIL
        pesan += f"📝 *DETAIL*\n"
        pesan += f"├ Nama Pelanggan : {row.get('Nama Pelanggan', '-')}\n"
        pesan += f"├ ID Cluster : {row.get('ID Cluster', '-')}\n"
        pesan += f"├ Nama Cluster : {row.get('Nama Cluster', '-')}\n"
        pesan += f"├ Household : {row.get('Household', '-')}\n"
        pesan += f"├ Jumlah ODP : {row.get('Jumlah ODP', '-')}\n"
        pesan += f"└ Label ODP : {row.get('Label ODP', '-')}\n\n"
        
        # NILAI
        pesan += f"💰 *NILAI*\n"
        pesan += f"├ Nilai BOQ : {row.get('Nilai BOQ', '-')}\n"
        pesan += f"└ Nilai CPP : {row.get('Nilai CPP', '-')}\n"
        pesan += f"━━━━━━━━━━━━━━━\n\n"
    
    if len(rows) > 5:
        pesan += f"_(menampilkan 5 dari {len(rows)} hasil)_"
    
    return pesan

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pesan = (
        "👋 Halo! Selamat datang di *Bot SDI Kalteng*\n\n"
        "Gunakan perintah berikut untuk mencari data:\n\n"
        "🔍 `/ihld [ID iHLD]`\n"
        "🔍 `/proyek [Nama Proyek]`\n"
        "🔍 `/idcluster [ID Cluster]`\n"
        "🔍 `/cluster [Nama Cluster]`\n"
        "🔍 `/odp [Label ODP]`\n\n"
        "Contoh: `/ihld TA-001`"
    )
    await update.message.reply_text(pesan, parse_mode="Markdown")

async def cari(update: Update, context: ContextTypes.DEFAULT_TYPE, kolom: str):
    if not context.args:
        await update.message.reply_text(f"⚠️ Masukkan kata kunci setelah perintah.\nContoh: `/{update.message.text.split()[0][1:]} TA-001`", parse_mode="Markdown")
        return
    
    keyword = " ".join(context.args)
    await update.message.reply_text(f"🔍 Mencari *{keyword}*...", parse_mode="Markdown")
    
    _, data = get_sheet_data()
    hasil = cari_data(kolom, keyword, data)
    pesan = format_hasil(hasil)
    
    await update.message.reply_text(pesan, parse_mode="Markdown")

async def cmd_ihld(update, context):
    await cari(update, context, "ID iHLD")

async def cmd_proyek(update, context):
    await cari(update, context, "Nama Proyek")

async def cmd_idcluster(update, context):
    await cari(update, context, "ID Cluster")

async def cmd_cluster(update, context):
    await cari(update, context, "Nama Cluster")

async def cmd_odp(update, context):
    await cari(update, context, "Label ODP")

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ihld", cmd_ihld))
    app.add_handler(CommandHandler("proyek", cmd_proyek))
    app.add_handler(CommandHandler("idcluster", cmd_idcluster))
    app.add_handler(CommandHandler("cluster", cmd_cluster))
    app.add_handler(CommandHandler("odp", cmd_odp))
    
    print("Bot berjalan...")
    app.run_polling()

if __name__ == "__main__":
    main()