# from attacut import tokenize
# import pandas as pd
# from sklearn.feature_extraction.text import TfidfTransformer, CountVectorizer
# from sklearn.naive_bayes import MultinomialNB
# import pickle  # ต้องใช้สำหรับบันทึกโมเดลและ Vectorizer
#
#
# # โหลดข้อมูลและฝึกโมเดล (ส่วนนี้ควรทำแค่ครั้งเดียวแล้วบันทึกโมเดลไว้)
# def train_and_save_model():
#     df = pd.read_csv('thai_rasa - กลอนรส.csv')
#     Xtrain = df['กลอน'].tolist()
#     Ytrain = df['รส'].tolist()
#
#     count_vect = CountVectorizer(tokenizer=tokenize)
#     Xtrain_count = count_vect.fit_transform(Xtrain)
#
#     tf_transformer = TfidfTransformer(use_idf=False)
#     tf_transformer.fit(Xtrain_count)
#
#     Xtrain_tf = tf_transformer.transform(Xtrain_count)
#     model_mnb = MultinomialNB()
#     model_mnb.fit(Xtrain_tf, Ytrain)
#
#     # **บันทึกโมเดลและ Vectorizer** (สำคัญมากสำหรับ Chatbot)
#     with open('model.pkl', 'wb') as f:
#         pickle.dump(model_mnb, f)
#     with open('vectorizer.pkl', 'wb') as f:
#         pickle.dump(count_vect, f)
#     with open('tfidf.pkl', 'wb') as f:
#         pickle.dump(tf_transformer, f)
#
#
# # ฟังก์ชันสำหรับทำนายผล (ส่วนที่บอตจะเรียกใช้)
# # ต้องโหลดโมเดลและ vectorizer ที่บันทึกไว้ในตอนเริ่มต้นรันโปรแกรม
# def predict_rasa(text_input):
#     # โหลดโมเดล (ทำแค่ครั้งเดียวเมื่อโปรแกรมเริ่มต้น)
#     # สมมติว่าไฟล์ .pkl ถูกโหลดไว้ในตัวแปร global
#
#     # 1. แปลงข้อความอินพุต (ใช้ .transform() เท่านั้น)
#     text_count = count_vect.transform([text_input])
#
#     # 2. แปลงเป็น TF-IDF
#     text_tf = tf_transformer.transform(text_count)
#
#     # 3. ทำนายผล
#     prediction = model_mnb.predict(text_tf)[0]
#     return prediction

from attacut import tokenize
import pandas as pd
from sklearn.feature_extraction.text import TfidfTransformer, CountVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle
import os  # ใช้ os เพื่อตรวจสอบไฟล์

# -------------------------------------------------------------
# 1. Global Variables: ใช้เก็บโมเดลที่ถูกโหลดเข้า RAM
# -------------------------------------------------------------
model_mnb = None
count_vect = None
tf_transformer = None


# -------------------------------------------------------------
# 2. ฟังก์ชันโหลดโมเดล: เพื่อนำไฟล์ .pkl เข้าสู่ตัวแปร Global
# -------------------------------------------------------------
def load_models():
    """ฟังก์ชันสำหรับโหลดโมเดลที่บันทึกไว้เข้าสู่ตัวแปร Global"""
    global model_mnb, count_vect, tf_transformer  # ต้องประกาศ global

    try:
        # โหลดโมเดลทั้งหมดจากไฟล์ .pkl
        with open('model.pkl', 'rb') as f:
            model_mnb = pickle.load(f)
        with open('vectorizer.pkl', 'rb') as f:
            count_vect = pickle.load(f)
        with open('tfidf.pkl', 'rb') as f:
            tf_transformer = pickle.load(f)
        return True
    except FileNotFoundError:
        print("❌ ERROR: ไม่พบไฟล์โมเดล .pkl กรุณาฝึกโมเดลก่อน")
        return False



# -------------------------------------------------------------
# 4. ฟังก์ชันทำนายผล (แก้ไขให้ใช้ตัวแปร Global ที่โหลดไว้)
# -------------------------------------------------------------
def predict_rasa(text_input: str) -> str:
    """ทำนายรสวรรณคดีจากข้อความอินพุต"""
    global model_mnb, count_vect, tf_transformer  # ประกาศใช้ตัวแปร Global

    # ตรวจสอบว่าโมเดลถูกโหลดแล้วหรือไม่
    if model_mnb is None:
        if not load_models():  # พยายามโหลดอีกครั้งถ้าโมเดลยังไม่มี
            return "โมเดลยังไม่พร้อมใช้งาน"

    # 1. แปลงข้อความอินพุต (ใช้ .transform() เท่านั้น)
    text_count = count_vect.transform([text_input])

    # 2. แปลงเป็น TF-IDF
    text_tf = tf_transformer.transform(text_count)

    # 3. ทำนายผล
    prediction = model_mnb.predict(text_tf)[0]
    return prediction