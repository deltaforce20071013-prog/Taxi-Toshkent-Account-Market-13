# Taxi Toshkent Account Market

Telegram Mini App uchun API. Hozirgi funksiyalar:
- Telegram `initData` HMAC tekshiruvi va foydalanuvchini ro‘yxatdan o‘tkazish
- E’lonlarni saqlash va ko‘rish
- Sotuvchining o‘z e’lonlarini ko‘rishi
- PostgreSQL (hosting) va SQLite (mahalliy sinov) qo‘llab-quvvatlashi

## Mahalliy ishga tushirish

Python 3.11+ talab qilinadi.

```bash
pip install -r requirements.txt
export BOT_TOKEN="BOTFATHER_TOKEN"
uvicorn main:app --host 0.0.0.0 --port 8000
```

Windows PowerShell:

```powershell
$env:BOT_TOKEN="BOTFATHER_TOKEN"
uvicorn main:app --host 0.0.0.0 --port 8000
```

SQLite avtomatik ishlaydi. Tekshiruv: `GET /health`. API hujjatlari: `/docs`.

## Render va PostgreSQL

1. Render’da Web Service yarating va repository sifatida ushbu GitHub loyihasini tanlang.
2. Docker runtime ishlatiladi. Dockerfile: `backend/Dockerfile`; Docker context: repository root.
3. Render’da PostgreSQL ma’lumotlar bazasini alohida yarating.
4. PostgreSQL’ning **Internal Database URL** qiymatini Web Service Environment ichidagi `DATABASE_URL` nomli secret qiymatiga kiriting. Web Service va PostgreSQL bir Render regionida bo‘lishi kerak.
5. `BOT_TOKEN` ni ham Environment/Secret sifatida kiriting. Tokenni GitHub fayllariga yoki chatga joylamang.
6. Deploy tugagach, `/health` manzilini oching. Javobdagi `database` qiymati `postgresql` bo‘lishi kerak.

`backend/render.yaml` faqat Web Service sozlamalarini ko‘rsatadi. PostgreSQL bazasini Render panelida alohida yarating va `DATABASE_URL` ni qo‘lda ulang. Tariflar va bepul foydalanish shartlari o‘zgarishi mumkin; xarajat talab qiladigan xizmatni yoqmang.

## Muhim xavfsizlik chegaralari

- O‘yin akkaunti paroli yoki boshqa kirish ma’lumotlarini hech qachon so‘ramang va saqlamang.
- To‘lov, pulni vaqtincha ushlab turish (escrow), komissiya yoki sotuvchiga pul o‘tkazish funksiyasi bu loyihada yo‘q.
- O‘yin ishlab chiquvchisining akkaunt savdosi bo‘yicha qoidalarini tekshiring. Savdo taqiqlangan bo‘lsa, akkauntlar bozorini ishga tushirmang.
- Haqiqiy foydalanuvchilar va pul bilan bog‘liq xizmatlar faqat qonuniy talablar, mos to‘lov provayderi va mas’ul voyaga yetgan operator bilan ko‘rib chiqilishi kerak.

## Production oldidan qolgan ishlar

- CORS `allow_origins` qiymatini faqat Mini App’ning haqiqiy HTTPS domeniga cheklash.
- Rate limit, spam himoyasi, moderatsiya va e’lonlarni tekshirish.
- Ma’lumotlar bazasi backup siyosatini sozlash.
- Backend URL’ni Mini App’dagi `API_BASE` qiymatiga ulash.
- Botni HTTPS Mini App URL bilan deploy qilish.
