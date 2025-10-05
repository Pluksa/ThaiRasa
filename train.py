from attacut import tokenize
import pandas as pd
from sklearn.feature_extraction.text import TfidfTransformer, CountVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle
import os  # ใช้ os เพื่อตรวจสอบไฟล์

def train_and_save_model(data_path='thai_rasa - กลอนรส.csv'):
    """ฟังก์ชันสำหรับฝึกโมเดลและบันทึกเป็นไฟล์ .pkl"""
    if not os.path.exists(data_path):
        print(f"⚠️ ERROR: ไม่พบไฟล์ข้อมูลที่พาธ: {data_path}")
        return

    print("--- เริ่มฝึกโมเดลและบันทึกไฟล์ ---")
    df = pd.read_csv(data_path)
    Xtrain = df['กลอน'].tolist()
    Ytrain = df['รส'].tolist()

    count_vect_new = CountVectorizer(tokenizer=tokenize)
    Xtrain_count = count_vect_new.fit_transform(Xtrain)

    # แนะนำให้เปลี่ยน use_idf=False เป็น True เพื่อเพิ่มความแม่นยำ
    tf_transformer_new = TfidfTransformer(use_idf=True)
    tf_transformer_new.fit(Xtrain_count)

    Xtrain_tf = tf_transformer_new.transform(Xtrain_count)
    model_mnb_new = MultinomialNB()
    model_mnb_new.fit(Xtrain_tf, Ytrain)

    # บันทึกโมเดลและ Vectorizer
    with open('model.pkl', 'wb') as f:
        pickle.dump(model_mnb_new, f)
    with open('vectorizer.pkl', 'wb') as f:
        pickle.dump(count_vect_new, f)
    with open('tfidf.pkl', 'wb') as f:
        pickle.dump(tf_transformer_new, f)
    print("--- ฝึกโมเดลและบันทึกไฟล์สำเร็จ ---")

if __name__ == '__main__':
    train_and_save_model()