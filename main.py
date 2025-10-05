# # main.py
#
# from fastapi import FastAPI, Request, HTTPException
# from contextlib import asynccontextmanager
# from linebot import LineBotApi, WebhookHandler
# from linebot.models import MessageEvent, TextMessage, TextSendMessage
#
# # 1. นำเข้า Logic การโหลดและทำนายจากไฟล์ model_service.py
# import model_service
#
# # ----------------------------------------------------------------------
# # 2. ตั้งค่า LINE API Keys (⚠️ ต้องเปลี่ยนเป็นค่าจริงของคุณ)
# # ----------------------------------------------------------------------
# LINE_CHANNEL_ACCESS_TOKEN = 'lxUa2ETkNxoSPUm0/D9ngMYsJ2s6WrGNzDi2izdMO6mkW3OvPait16CKR7IxkaX9ShilkXvQS2553yLvNWc9woi3F8QS1vEMiBXwpBYMoFFJsnhIhIpwey+eJvX1RZovuPUtnCAybcdtLp05g8kWugdB04t89/1O/w1cDnyilFU='
# LINE_CHANNEL_SECRET = 'd258b98e52a22a99a0910d11260b6394'
#
# line_bot_api = LineBotApi(LINE_CHANNEL_ACCESS_TOKEN)
# handler = WebhookHandler(LINE_CHANNEL_SECRET)
#
#
# # ----------------------------------------------------------------------
# # 3. FastAPI Lifespan (จัดการการโหลดโมเดล)
# # ----------------------------------------------------------------------
# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     """รันตอน Startup เพื่อโหลดโมเดลเข้า RAM"""
#     print("--- 🚀 FastAPI Server Startup ---")
#
#     # เรียกฟังก์ชัน load_models จาก model_service.py
#     success = model_service.load_models()
#     if success:
#         print("✅ โมเดลถูกโหลดเข้า RAM เรียบร้อย!")
#
#     yield  # API พร้อมใช้งาน
#
#
# # ----------------------------------------------------------------------
# # 4. FastAPI App Initialization
# # ----------------------------------------------------------------------
# app = FastAPI(lifespan=lifespan)
#
#
# # ----------------------------------------------------------------------
# # 5. API Endpoint สำหรับ LINE Webhook
# # ----------------------------------------------------------------------
# @app.post("/callback")
# async def handle_callback(request: Request):
#     """Webhook URL ที่ LINE Server จะส่งข้อมูลมา"""
#     signature = request.headers.get('X-Line-Signature', '')
#     body = await request.body()
#
#     try:
#         handler.handle(body.decode(), signature)
#     except Exception:
#         raise HTTPException(status_code=400, detail="Invalid Request or Signature")
#
#     return 'OK'
#
#
# # ----------------------------------------------------------------------
# # 6. Logic การประมวลผลข้อความ (ใช้ LINE SDK Handler)
# # ----------------------------------------------------------------------
# @handler.add(MessageEvent, message=TextMessage)
# def handle_message(event):
#     """จัดการ Event ข้อความตัวอักษรที่ผู้ใช้พิมพ์เข้ามา"""
#     user_text = event.message.text
#
#     # 1. ทำนายผล โดยเรียกใช้ Logic จาก model_service
#     rasa_result = model_service.predict_rasa(user_text)
#
#     # 2. สร้างข้อความตอบกลับ
#     reply_message = f"ข้อความนี้มีรสวรรณคดี: {rasa_result}"
#
#     # 3. ส่งข้อความกลับไปหาผู้ใช้ผ่าน LINE API
#     line_bot_api.reply_message(
#         event.reply_token,
#         TextSendMessage(text=reply_message)
#     )
#
#
# # ----------------------------------------------------------------------
# # 7. Endpoint สำหรับทดสอบโมเดล (เข้าผ่าน Browser ได้)
# # ----------------------------------------------------------------------
# @app.get("/predict")
# def test_predict(text: str = "รักมากทรามวัย"):
#     rasa = model_service.predict_rasa(text)
#     return {"input": text, "rasa": rasa}

from fastapi import FastAPI, Request, HTTPException
from contextlib import asynccontextmanager
from linebot import LineBotApi, WebhookHandler
from linebot.models import MessageEvent, TextMessage, TextSendMessage
import model_service
import os # 👈 1. เพิ่มการ import os

# ----------------------------------------------------------------------
# 2. ตั้งค่า LINE API Keys (⚠️ เปลี่ยนไปอ่านค่าจาก Environment Variables)
# ----------------------------------------------------------------------
# Token ของคุณจะถูกเก็บไว้ใน Render Environment Variables
# และถูกดึงมาใช้ด้วย os.environ.get()
LINE_CHANNEL_ACCESS_TOKEN = os.environ.get('LINE_CHANNEL_ACCESS_TOKEN')
LINE_CHANNEL_SECRET = os.environ.get('LINE_CHANNEL_SECRET')

# ตรวจสอบว่า Keys ถูกโหลดมาหรือไม่ ก่อนสร้าง LineBotApi
if not LINE_CHANNEL_ACCESS_TOKEN or not LINE_CHANNEL_SECRET:
    # ⚠️ ควรเพิ่มการจัดการ Error ที่นี่ ถ้า Keys ไม่ถูกตั้งค่า
    raise RuntimeError("LINE_CHANNEL_ACCESS_TOKEN or LINE_CHANNEL_SECRET not found in environment variables.")

# ใช้ตัวแปรที่ดึงจาก os.environ.get()
line_bot_api = LineBotApi(LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(LINE_CHANNEL_SECRET)

# 3. FastAPI Lifespan (จัดการการโหลดโมเดล)
# ----------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    """รันตอน Startup เพื่อโหลดโมเดลเข้า RAM"""
    print("--- 🚀 FastAPI Server Startup ---")

    # เรียกฟังก์ชัน load_models จาก model_service.py
    success = model_service.load_models()
    if success:
        print("✅ โมเดลถูกโหลดเข้า RAM เรียบร้อย!")

    yield  # API พร้อมใช้งาน


# ----------------------------------------------------------------------
# 4. FastAPI App Initialization
# ----------------------------------------------------------------------
app = FastAPI(lifespan=lifespan)


# ----------------------------------------------------------------------
# 5. API Endpoint สำหรับ LINE Webhook
# ----------------------------------------------------------------------
@app.post("/callback")
async def handle_callback(request: Request):
    """Webhook URL ที่ LINE Server จะส่งข้อมูลมา"""
    signature = request.headers.get('X-Line-Signature', '')
    body = await request.body()

    try:
        handler.handle(body.decode(), signature)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid Request or Signature")

    return 'OK'


# ----------------------------------------------------------------------
# 6. Logic การประมวลผลข้อความ (ใช้ LINE SDK Handler)
# ----------------------------------------------------------------------
@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    """จัดการ Event ข้อความตัวอักษรที่ผู้ใช้พิมพ์เข้ามา"""
    user_text = event.message.text

    # 1. ทำนายผล โดยเรียกใช้ Logic จาก model_service
    rasa_result = model_service.predict_rasa(user_text)

    # 2. สร้างข้อความตอบกลับ
    reply_message = f"ข้อความนี้มีรสวรรณคดี: {rasa_result}"

    # 3. ส่งข้อความกลับไปหาผู้ใช้ผ่าน LINE API
    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=reply_message)
    )


# ----------------------------------------------------------------------
# 7. Endpoint สำหรับทดสอบโมเดล (เข้าผ่าน Browser ได้)
# ----------------------------------------------------------------------
@app.get("/predict")
def test_predict(text: str = "รักมากทรามวัย"):
    rasa = model_service.predict_rasa(text)
    return {"input": text, "rasa": rasa}