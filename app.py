from flask import Flask, request, jsonify, render_template, send_file
import pandas as pd
from datetime import datetime
from deep_translator import GoogleTranslator
import os

app = Flask(__name__)
results = []

def safe_translate(text):
    """글자 수 제한(5000자)을 피하기 위해 텍스트를 나누어 번역합니다."""
    if not text: return ""
    translator = GoogleTranslator(source='auto', target='ko')
    
    # 2000자 단위로 나누어 번역 (안전하게)
    chunks = [text[i:i+2000] for i in range(0, len(text), 2000)]
    translated_parts = [translator.translate(chunk) for chunk in chunks]
    return " ".join(translated_parts)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    try:
        data = request.get_json()
        user_text = data.get("text", "").strip()

        if not user_text:
            return jsonify({"result": "텍스트를 입력해주세요."}), 400

        # 글자 수 제한 해결을 위한 안전 번역 함수 호출
        translated = safe_translate(user_text)
        
        result_display = f"[번역 결과]\n{translated}\n\n[상태] 긴 문장 처리 완료 (무료 버전)"
        
        results.append({"시각": datetime.now().strftime("%H:%M:%S"), "원본": user_text, "번역": translated})
        return jsonify({"result": result_display})

    except Exception as e:
        print(f"상세 에러: {e}")
        return jsonify({"result": f"번역 중 오류가 발생했습니다. (글자 수 확인 필요)"}), 500

@app.route("/download")
def download():
    if not results: return "데이터 없음", 400
    filename = "medical_data.xlsx"
    pd.DataFrame(results).to_excel(filename, index=False)
    return send_file(filename, as_attachment=True)

if __name__ == "__main__":
    app.run(host='127.0.0.1', port=5000, debug=True)
