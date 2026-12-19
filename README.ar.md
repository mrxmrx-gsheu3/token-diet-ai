<div align="center" dir="rtl">

<img src="./assets/banner.jpg" alt="token-diet-ai banner" width="100%" />

# token-diet-ai

**قلّص استهلاك التوكنات بنسبة 60–98%، واحمِ مفاتيح API من التسريب، وبدّل تلقائياً بين 6 مزودين مجانيين + Ollama المحلي — بدون أي مكتبات خارجية.**

[English](./README.md) · [العربية](./README.ar.md)

[![GitHub Stars](https://img.shields.io/github/stars/mrxmrx-gsheu3/token-diet-ai?style=for-the-badge&color=22C55E&labelColor=09090B)](https://github.com/mrxmrx-gsheu3/token-diet-ai/stargazers)
[![License: MIT](https://img.shields.io/badge/License-MIT-white?style=for-the-badge&labelColor=09090B)](./LICENSE)
[![Benchmark](https://img.shields.io/badge/Verified_Savings-83.6%25-22C55E?style=for-the-badge&labelColor=09090B)](#نتائج-الاختبار-الفعلي)

</div>

---

<div dir="rtl">

## نتائج الاختبار الفعلي

نتيجة حقيقية من أمر `python3 scripts/token_diet.py --bench`:

| الوضع | قبل (توكن) | بعد (توكن) | التوفير |
| --- | ---: | ---: | ---: |
| JSON (`--compact`) | 1,429 | 589 | **-58.8%** |
| السجلات (`--log`) | 2,225 | 43 | **-98.1%** |
| HTML (`--html`) | 78 | 26 | **-66.7%** |
| فهرس الكود (`--outline`) | 477 | 33 | **-93.1%** |
| **الإجمالي** | **4,209** | **691** | **-83.6%** |

</div>

---

<p align="center">
  <img src="./assets/architecture.jpg" alt="architecture" width="100%" />
</p>

<p align="center">
  <img src="./assets/preview.jpg" alt="preview" width="100%" />
</p>

---

<div dir="rtl">

## المزودون المجانيون (`API_URL` رسمية متوافقة مع OpenAI)

| المزود | رابط `API_URL` | المفتاح | رابط التسجيل الرسمي |
| --- | --- | --- | --- |
| **Ollama (محلي)** | `http://localhost:11434/v1` | لا يحتاج مفتاح | [ollama.com/download](https://ollama.com/download) |
| **Groq** | `https://api.groq.com/openai/v1` | `GROQ_API_KEY` | [console.groq.com/keys](https://console.groq.com/keys) |
| **Google AI Studio** | `https://generativelanguage.googleapis.com/v1beta/openai` | `GEMINI_API_KEY` | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) |
| **OpenRouter Free** | `https://openrouter.ai/api/v1` | `OPENROUTER_API_KEY` | [openrouter.ai/keys](https://openrouter.ai/keys) |
| **Cerebras** | `https://api.cerebras.ai/v1` | `CEREBRAS_API_KEY` | [cloud.cerebras.ai](https://cloud.cerebras.ai) |
| **GitHub Models** | `https://models.inference.ai.azure.com` | `GITHUB_TOKEN` | [github.com/settings/tokens](https://github.com/settings/tokens) |

## جميع المميزات الـ 20 المدمجة

- **توفير التوكنات (1–9):** ضغط JSON، فلتر السجلات (`log-sniper`)، فهرس الكود (`--outline`)، ضغط الـ diff، تنظيف HTML إلى Markdown، ضغط السياق (`--pack`)، عدّاد التوفير الحي (`--stats`)، كاش محلي (`--cache` بـ 0 توكن عند التكرار)، وتقسيم الملفات الضخمة (`--chunk`).
- **الراوتر والأمان وOllama (10–15):** راوتر موحد لـ 6 مزودين، تحويل تلقائي عند `429 Rate Limit`، فاحص النظام والمساحة والمفاتيح (`--doctor`)، اختيار الموديل حسب الصعوبة (`fast/smart/code`)، دليل وتحميل نماذج Ollama حسب الرام (`--ollama-models` / `--pull`)، وحارس إخفاء المفاتيح السرية (`--guard`).
- **سهولة التشغيل والتوافق (16–20):** معالج إعداد `.env` تفاعلي (`--wizard`)، قائمة أرقام لـ Termux (`termux_run.sh`)، اختبار قياس حقيقي (`--bench`)، قواعد جاهزة لجميع الوكلاء، وبرومبت جاهز لتطبيقات الشات السحابية (`CHAT_PROMPT.txt`).

## التثبيت بضغطة واحدة

### Termux (أندرويد — الأسهل)
</div>

```bash
pkg update -y && pkg install -y python git && git clone https://github.com/mrxmrx-gsheu3/token-diet-ai.git && cd token-diet-ai && bash termux_run.sh
```

<div dir="rtl">

### Claude Code / Gemini / Codex
</div>

```bash
git clone https://github.com/mrxmrx-gsheu3/token-diet-ai.git && cd token-diet-ai && bash install.sh --all
```

<div dir="rtl">

### ملاحظة مهمة لتطبيقات الشات السحابية
تطبيقات مثل Gemini أو ChatGPT على الويب تمنع تشغيل أوامر التيرمكس أو تحميل Ollama داخل السحابة لأسباب أمنية — لذلك في هذا الوضع استخدم ملف `CHAT_PROMPT.txt` أو ارفع `SKILL.md` لتطبيق قواعد توفير التوكنات وإخفاء الأسرار مباشرة داخل المحادثة، وشغّل السكربتات الكاملة على **Termux** أو جهازك الشخصي.

لا تنسَ دعم المستودع بـ **نجمة ⭐** على GitHub!
</div>
