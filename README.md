<div dir="rtl">

<div align="center">

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg"><img src="assets/hero-light.svg" alt="خوشخط" width="100%"></picture>

**قلم متن‌باز فارسی و لاتین، با ۷ وزن و ۶ شکل نقطه.**

[![CI](https://github.com/dastyar-io/khoshkhat-open-font/actions/workflows/ci.yml/badge.svg)](https://github.com/dastyar-io/khoshkhat-open-font/actions/workflows/ci.yml)
[![License: OFL 1.1](https://img.shields.io/badge/license-SIL%20OFL%201.1-d9231d)](OFL.txt)

**فارسی** · [English](README.en.md)

[سایت](https://dastyar-io.github.io/khoshkhat-open-font/) · [دانلود](https://github.com/dastyar-io/khoshkhat-open-font/releases/latest) · [نقطه‌بازی](https://dastyar-io.github.io/khoshkhat-open-font/game.html) · [پوسترساز](https://dastyar-io.github.io/khoshkhat-open-font/poster.html)

</div>

خوشنویس‌ها اندازه‌ی حرف را با نقطه می‌سنجند. در قلم خوشخط هم نقطه شکل خودش را دارد: شش شکل در یک فایل، که با یک تنظیم عوض می‌شوند و فاصله و اتصال حرف‌ها را به هم نمی‌زنند.

## شکل نقطه

<img src="assets/images/dots.png" alt="کلمه‌ی «پیچش» با شش شکل نقطه" width="100%">

| شکل | در قلم اصلی | خانواده‌ی جدا |
|---|---|---|
| قلمی (پیش‌فرض) | | `KhoshKhat` |
| میله‌ای | `ss01` | `KhoshKhat Bar` |
| مربع | `ss02` | `KhoshKhat Square` |
| لوزی | `ss03` | `KhoshKhat Diamond` |
| دایره | `ss04` | `KhoshKhat Circle` |
| گرد پیوسته | `ss05` | `KhoshKhat CircleBar` |

در نرم‌افزار طراحی و CSS از ستون دوم استفاده کنید. برنامه‌ای که «Stylistic Sets» ندارد، خانواده‌ی جدا را لازم دارد.

## وزن‌ها

<img src="assets/images/weights.png" alt="هفت وزن، از پر با وزن ۳۰۰ تا کوه با وزن ۹۰۰" width="100%">

## نصب

فایل `KhoshKhat.zip` را از [صفحه‌ی انتشار](https://github.com/dastyar-io/khoshkhat-open-font/releases/latest) بگیرید.

> [!IMPORTANT]
> یا فایل‌های `fonts/ttf` را نصب کنید یا فایل `fonts/variable` را. نام این دو یکی است و نصب هم‌زمانشان در بعضی برنامه‌ها تداخل می‌سازد.

- **ویندوز:** فایل‌ها را انتخاب کنید، راست‌کلیک کنید و گزینه‌ی «Install for all users» را بزنید.
- **مک:** فایل‌ها را در برنامه‌ی «Font Book» بیندازید.
- **لینوکس:** فایل‌ها را در `~/.local/share/fonts` بگذارید و دستور `fc-cache -f` را اجرا کنید.

## استفاده در وب

محتوای `KhoshKhat-Web.zip` را در پروژه بگذارید:

```html
<link rel="stylesheet" href="/fonts/khoshkhat.css">
<style>
  body   { font-family: "KhoshKhat", sans-serif; line-height: 1.9; }
  .title { font-weight: 800; font-feature-settings: "ss03"; }
</style>
```

> [!TIP]
> اگر بعد از `font-feature-settings` ویژگی کوتاه `font:` را بنویسید، شکل نقطه به حالت پیش‌فرض برمی‌گردد. اندازه و وزن را جدا بنویسید یا `font:` را اول بیاورید.

### نقطه‌ی رنگی

فایل `KhoshKhat Color` فقط نقطه‌ها را رنگ می‌کند و حرف‌ها رنگ متن را می‌گیرند. متن همچنان انتخاب و کپی می‌شود.

```html
<link rel="stylesheet" href="/fonts/khoshkhat-color.css">
<style>
  @font-palette-values --my-dots {
    font-family: "KhoshKhat Color";
    override-colors: 0 #1f3fc4;
  }
  h1 { font-family: "KhoshKhat Color", "KhoshKhat", sans-serif; font-palette: --my-dots; }
</style>
```

توضیح «چگونه ساخته شد» در [این صفحه](documentation/DESIGN.md) آمده است: تفاوت با قلم Google Sans، منشأ شکل حرف‌ها و نقش هوش مصنوعی (به انگلیسی).

## نمونه‌ها

<img src="assets/images/samples.png" alt="قلم خوشخط روی روزنامه، تابلوی جاده، قوطی چای، گوشی، بلیت، کتاب و دفتر مشق" width="100%">

<img src="assets/images/posters.png" alt="هشت پوستر با قلم خوشخط" width="100%">

پوسترها با [پوسترساز سایت](https://dastyar-io.github.io/khoshkhat-open-font/poster.html) ساخته شده‌اند. فایل SVG و PNG آن‌ها در پوشه‌ی [`assets/posters`](assets/posters) است. لوگو، الگوی نقطه و [کاتالوگ PDF](assets/specimen/KhoshKhat-Specimen.pdf) هم در [`assets`](assets) هستند.

| | |
|---|---|
| <img src="assets/images/game.png" alt="نقطه‌بازی"> | <img src="assets/images/measure.png" alt="نقطه‌سنج"> |
| [نقطه‌بازی](https://dastyar-io.github.io/khoshkhat-open-font/game.html): نقطه‌های افتاده را سر جایشان بگذارید. | [نقطه‌سنج](https://dastyar-io.github.io/khoshkhat-open-font/measure.html): اندازه‌ی هر حرف، با نقطه. |

## چه چیزهایی دارد و چه چیزهایی ندارد

- حروف فارسی و عربی، بخشی از حروف زبان‌های دیگر با خط عربی، و لاتین پایه و گسترده را دارد.
- شکل فارسی دقیق بررسی شده است. زبان‌های دیگر با خط عربی هنوز بررسی نشده‌اند.
- حروف ترکیبی و شکل‌های جایگزین لاتین منبع اصلی در این قلم نیستند.

## ساختن از منبع

```bash
pip install -r requirements.txt
sh scripts/build.sh
python scripts/test_fonts.py
```

فایل‌های قابل ویرایش در پوشه‌ی `sources` هستند. مراحل انتشار نسخه‌ی تازه در [`docs/RELEASING.md`](docs/RELEASING.md) و راه مشارکت در [`CONTRIBUTING.md`](CONTRIBUTING.md) آمده است.

## مجوز و منبع

مجوز این قلم [SIL Open Font License 1.1](OFL.txt) است. استفاده در سایت، برنامه، چاپ، ویدیو و لوگو آزاد است، تجاری یا غیرتجاری. فروش خود فایل قلم به‌تنهایی مجاز نیست.

قلم خوشخط نسخه‌ی تغییریافته‌ی قلم متن‌باز [Google Sans](https://github.com/googlefonts/googlesans) (کامیت `d063522`) است. به گوگل وابسته نیست و گوگل آن را تأیید نکرده است. نام «Google Sans» نشان تجاری Google LLC است.

کاری از [دستیار](https://dastyar.io)، سازنده‌ی [قلم دستخط](https://github.com/dastyar-io/dastkhat-font).

</div>
