from google import genai
from dotenv import load_dotenv
import os
import time
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY tidak ditemukan")

client = genai.Client(api_key=api_key)

SYSTEM_PROMPT = "kamu adalah seorang asisten, bantu saya menjelaskan apa itu python max 10 kata"
chat_history  = []
MODEL         = "gemini-2.5-flash"

def prompt_builder(system_prompt, chat_history, user_message):
    """
    untuk membangun prompt yang akan dikirim ke fungsi api_handler
    """
    messages = []
    messages.append({"role": "system", "content": system_prompt})
    messages.extend(chat_history)
    messages.append({"role": "user", "content": user_message})
    return messages
def api_handler(model_name, messages):
    system = messages[0]
    chat_messages = messages[1:]
    
    gemini_messages = []       
    for msg in chat_messages:
        role = "model" if msg["role"] == "assistant" else msg["role"]
        gemini_messages.append({
            "role": role,
            "parts": [{"text": msg["content"]}]
        })

    
    # 3. Panggil API
    for attempt in range(3):        # coba maksimal 3x
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=gemini_messages,
                config={"system_instruction": system["content"]}
            )
            return response.text    # kalau berhasil, langsung return
        except Exception as e:
            print(f"Error: {e}")
            if attempt < 2:         # kalau belum percobaan terakhir
                print("Mencoba ulang...")
                time.sleep(2)       # tunggu 2 detik
    
    return None    
def history_handler(chat_history, user_message, response):
    # simpan pesan user
    chat_history.append({"role": "user", "content": user_message})
    # simpan jawaban model
    chat_history.append({"role": "assistant", "content": response})
    max_history = 10
    if len(chat_history) > max_history * 2:  # karena setiap interaksi ada 2 pesan (user + assistant)
        del chat_history[:2]  # hapus interaksi paling lama (2 pesan)
        print(f"[DEBUG] Panjang history: {len(chat_history)}")
def main():
    print("Chat dimulai. Ketik /exit untuk keluar, /reset untuk reset history.")
    
    while True:
        user_message = input("You: ").strip()
        if not user_message:
            print("Pesan tidak boleh kosong. Silakan coba lagi.")
            continue
        
        if user_message == "/exit":
            print("Chat selesai.")
            break
        
        elif user_message == "/reset":
            chat_history.clear()
            print("History direset.")
        
        else:
            messages = prompt_builder(SYSTEM_PROMPT, chat_history, user_message)
            start_time = time.time()
            response = api_handler(MODEL, messages)
            
            if response is None:
                print("Gagal mendapatkan respon dari model setelah beberapa percobaan.")
                continue
            print(f"AI: {response}")
            end_time = time.time()
            print(f"Waktu respon: {end_time - start_time:.2f} detik")
            history_handler(chat_history, user_message, response)
if __name__ == "__main__":
    main()
