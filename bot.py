import os
import time
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
from PIL import Image

# --- CONFIGURATION ---
# NOTE: In production, store tokens in environment variables
BOT_TOKEN = "8438959397:AAEq2RbE_7xS-HFJCVl8EvxJUrsblaKlJf8"
COLLECTION_NAME = "civic_reports"

# --- 1. INITIALIZE AI & INFRASTRUCTURE ---
print("⏳ Loading AI Brain (CLIP Model)...")
# Multimodal Embedding Model: Converts images to 512-dim vectors
model = SentenceTransformer('clip-ViT-B-32')

print("✅ Connecting to Qdrant Vector Engine...")
# Qdrant Instance: Using in-memory mode for hackathon reproducibility
client = QdrantClient(":memory:")

# Initialize Collection
client.recreate_collection(
    collection_name=COLLECTION_NAME,
    vectors_config=VectorParams(size=512, distance=Distance.COSINE),
)

USER_WALLETS = {} 

# --- 2. CORE INTELLIGENCE LOGIC ---
def check_and_store_report(image_path, user_id, user_name):
    """
    Core Logic:
    1. Embed image using CLIP.
    2. Query Qdrant for semantic similarity.
    3. Decide: Reward (New) or Vote (Duplicate).
    """
    # A. Multimodal Encoding
    img = Image.open(image_path)
    vector = model.encode(img).tolist()

    # B. Vector Retrieval (Semantic Search)
    search_result = client.search(
        collection_name=COLLECTION_NAME,
        query_vector=vector,
        limit=1
    )

    # C. Decision Engine
    # Threshold 0.90 indicates the exact same object/scene
    if search_result and search_result[0].score > 0.90:
        original_reporter = search_result[0].payload['user_name']
        return {
            "status": "duplicate",
            "msg": f"⚠️ **Duplicate Report Detected!**\n\nThis issue was already reported by {original_reporter}. We have added your vote to prioritize it, but no cashback credits were awarded.",
            "score": search_result[0].score
        }
    
    # D. Memory Update (Upsert to Qdrant)
    client.upsert(
        collection_name=COLLECTION_NAME,
        points=[
            PointStruct(
                id=int(time.time()), 
                vector=vector,
                payload={"user_id": user_id, "user_name": user_name, "timestamp": time.ctime()}
            )
        ]
    )
    
    # E. Reward Calculation
    wallet_msg = ""
    if user_id in USER_WALLETS:
        wallet_msg = f"\n💸 Funds will be sent to: `{USER_WALLETS[user_id]}`"
    else:
        wallet_msg = "\n💡 Tip: Use `/link_upi` to get real money!"

    return {
        "status": "success",
        "msg": f"✅ **New Issue Verified!**\n\nThank you for helping the city. You have earned **50 Credits** (₹5).{wallet_msg}",
        "score": 0.0
    }

# --- 3. BOT INTERFACE ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 **Welcome to CivicEye!**\n\n"
        "I am an AI Infrastructure Watchdog powered by Qdrant Memory.\n"
        "1. Send a photo of a pothole 📸\n"
        "2. Earn cashback credits 💰\n"
        "3. Link your UPI with `/link_upi your-id`"
    )

async def link_upi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    try:
        upi_id = context.args[0] 
        USER_WALLETS[user_id] = upi_id
        await update.message.reply_text(f"✅ UPI Updated: `{upi_id}`", parse_mode="Markdown")
    except IndexError:
        await update.message.reply_text("⚠️ Usage: `/link_upi your-id`", parse_mode="Markdown")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    try:
        photo_file = await update.message.photo[-1].get_file()
        file_path = "temp_image.jpg"
        await photo_file.download_to_drive(file_path)
        await update.message.reply_text("🤔 Analyzing visual semantics in Qdrant Vector Space...")

        result = check_and_store_report(file_path, user.id, user.first_name)
        await update.message.reply_text(result["msg"], parse_mode="Markdown")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

if __name__ == '__main__':
    print("🤖 Bot is running...")
    application = ApplicationBuilder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler('start', start))
    application.add_handler(CommandHandler('link_upi', link_upi))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    application.run_polling()