# AFFILIATE SIGNUP PACK - готови отговори за формите

Акаунтите трябва да се регистрират **от теб** (данъчни данни, банка, OTP, подпис под
условията). Този файл съдържа готовите текстове за попълване, за да ти отнеме минути.

## Какво да имаш под ръка (общо)

- имейл + телефон за OTP (същият имейл, с който е GitHub акаунтът `vladi500k`)
- банкова сметка (IBAN) за изплащане; за Amazon/EPN - данъчна декларация **W-8BEN**
  (попълва се онлайн в „tax interview", не е нужно да я пращаш на хартия)
- ЕГН/ЛНЧ или ЕИК, ако си фирма (за БГ деклариране)
- линковете по-долу

## Линковете, които да подаваш

- Сайт (EN): https://vladi500k.github.io/FunPrint/
- Сайт (BG): https://vladi500k.github.io/FunPrint/bg/
- Shop страница: https://vladi500k.github.io/FunPrint/shop/
- GitHub репо: https://github.com/vladi500k/FunPrint

## Описание на сайта (copy-paste)

**Кратко (EN):**
> FunPrintBridge - free open-source Windows print bridge for the FunPrint MX06 / FunPrint
> Mini 58 mm Bluetooth LE thermal printer: print from Word, Notepad, IrfanView or a browser,
> endless paper, 384 dots, no phone app.

**Дълго (EN):**
> FunPrintBridge turns a pocket 58 mm Bluetooth LE thermal printer (FunPrint MX06 / FunPrint
> Mini, "cat printer" class) into a normal Windows printer. A virtual PostScript printer
> writes to a spool file, bridge.py converts it (Ghostscript -> PyMuPDF -> Pillow) to 384-dot
> 1-bit rows and streams them over Bluetooth LE. The site documents the protocol, the setup
> (install.ps1, fix.ps1), a test report and a Shop page with marketplace links for the
> printer, plus a bilingual (EN/BG) FAQ.

**Кратко (BG):**
> FunPrintBridge - безплатен open-source Windows мост за 58 mm Bluetooth LE термопринтера
> FunPrint MX06 / FunPrint Mini: печат от Word, Notepad, IrfanView или браузър, безкрайна
> хартия, 384 точки, без приложение на телефона.

**Категория:** Computer peripherals / Printers / Electronics / DIY & tech hobby.
**Езици:** English + Bulgarian. **Пазари:** EU, US, IN.
**Трафик:** GitHub репо + GitHub Pages сайт + TikTok/Instagram кратки видеа (EN/BG) + QR код
на рекламен банер. Оценка на посещенията: честно (нов проект - „0-500/месец" в началото).

## 1) Amazon Associates (избери Germany / amazon.de)

1. Отвори https://affiliate-program.amazon.com/ -> избери държава **Germany**.
2. Влез с Amazon акаунт (или създай) -> *Sign up*.
3. Полета: име, адрес, **сайт/приложение** (сложи линка към сайта), описание (горе),
   „How do you drive traffic?" -> *Website* + *Social media* (ако имаш TikTok/Instagram).
4. След одобрение: *Account -> Account Settings* -> **Tracking IDs**; добави нов ID за
   сайта (напр. `funprint-21`) -> това е стойността за `AMAZON_DE_TAG`.
5. Данъци: *Tax interview* -> W-8BEN (физическо лице) -> попълва се онлайн.
6. Плащане: *Payment -> Add payment method* (банков превод в EUR за DE програмата).
7. ⚠️ Направи **3 продажби в 180 дни**, иначе акаунтът се затваря.

## 2) Flipkart Affiliate (или EarnKaro)

1. https://affiliate.flipkart.com/ -> *Sign up* (имейл + OTP).
2. Профил: сайт/канал (линка към сайта + TikTok ако имаш), описание.
3. Одобрение -> от панела копирай **affiliate ID** -> стойност за `FLIPKART_AFFID`.
4. Ако плащанията не стават за БГ - ползвай **EarnKaro**: поставяш линка на продукта ->
   получаваш earning link -> пращаш ми го като `ALIEXPRESS_LINK`-подобен приоритет
   (аз ще го сложа като Flipkart линк в `STORES`).

## 3) eBay Partner Network

1. https://partnernetwork.ebay.com/ -> *Sign Up*.
2. Профил: сайт (линка), описание, категории
3. След одобрение: *Campaigns* -> създай campaign -> копирай **campid** (число) ->
   стойност за `EBAY_CAMPID`.
4. Плащане/данъци: EPN изисква данъчна форма за не-САЩ (W-8BEN) + PayPal/банка.

## 4) AliExpress Portals

1. https://portals.aliexpress.com/ -> вход с обикновен AliExpress акаунт.
2. *Profile -> Promotion channels*: добави сайта/канала -> изчакай одобрение.
3. *Links -> Create link*: линк към търсенето „MX06 58mm thermal printer" ->
   получаваш `https://s.click.aliexpress.com/e/_XXXX` -> стойност за `ALIEXPRESS_LINK`.

## След като имаш ID-тата - 2 варианта

**А) Автоматично (препоръчано):** GitHub -> repo FunPrint -> *Settings -> Secrets and
variables -> Actions -> Variables* -> New repository variable:

| Name | Примерна стойност |
|---|---|
| `AMAZON_TAG` | `vladi500k-20` (US) |
| `AMAZON_DE_TAG` | `vladi500k-21` (EU) |
| `FLIPKART_AFFID` | от панела |
| `EBAY_CAMPID` | `5338123456` |
| `ALIEXPRESS_LINK` | `https://s.click.aliexpress.com/e/_XXXX` |

После: *Actions -> Shop (affiliate links) -> Run workflow*. Workflow-ът регенерира
`docs/shop/` + `docs/bg/shop/`, пуска `check_site.py` и commit-ва сам, ако има промяна.

**Б) Ръчно (локално):**
```powershell
cd C:\FunPrintBridge
$env:AMAZON_DE_TAG='vladi500k-21'; $env:FLIPKART_AFFID='...'
python scripts\make_shop.py
git add -A; git commit -m "affiliate ids"; git push
```
