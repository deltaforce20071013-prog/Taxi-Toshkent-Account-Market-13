# Taxi Toshkent Account Market

Telegram Mini App uchun boshlang‘ich API. Hozirgi bosqichda:
- Telegram initData HMAC tekshiruvi
- Telegram foydalanuvchisini ro‘yxatdan o‘tkazish
- E’lonlarni saqlash va ko‘rish
- Mashinalar ro‘yxatini JSON sifatida saqlash

## Muhim xavfsizlik chegaralari
- O‘yin akkaunti paroli yoki boshqa kirish ma’lumotlarini hech qachon so‘ramang va saqlamang.
- To‘lov, pulni vaqtincha ushlab turish (escrow), komissiya yoki sotuvchiga pul o‘tkazish funksiyasi bu loyihada yo‘q.
- O‘yin ishlab chiquvchisining akkaunt savdosi bo‘yicha qoidalarini tekshiring. Savdo taqiqlangan bo‘lsa, akkauntlar bozorini ishga tushirmang.
- Haqiqiy foydalanuvchilar va pul bilan bog‘liq xizmatlar faqat qonuniy talablar, mos to‘lov provayderi va mas’ul voyaga yetgan operator bilan ko‘rib chiqilishi kerak.

## Ishga tushirish
Python 3.11+:
    pip install -r requirements.txt
    export BOT_TOKEN="BOTFATHER_TOKEN"
    uvicorn main:app --host 0.0.0.0 --port 8000

Windows PowerShell:
    $env:BOT_TOKEN="BOTFATHER_TOKEN"
    uvicorn main:app --host 0.0.0.0 --port 8000

Tekshiruv: GET /health. API hujjatlari: /docs.

## Production oldidan
1. HTTPS hosting ishlating.
2. BOT_TOKEN ni faqat hosting Secrets/Environment Variables ichiga kiriting. GitHub'ga yozmang.
3. SQLite o‘rniga boshqariladigan PostgreSQL ishlating.
4. CORS allow_origins qiymatini faqat haqiqiy Mini App domeniga cheklang.
5. Rate limit, spam himoyasi, moderation va e’lon tekshiruvi qo‘shing.
6. Telegram bot va Mini App URL sozlang.
