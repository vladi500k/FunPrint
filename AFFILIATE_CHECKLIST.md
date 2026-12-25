# AFFILIATE CHECKLIST - как да печелиш от Shop таба

Целта: всеки линк в `docs/shop/` (EN) и `docs/bg/shop/` (BG) да носи твоя партньорски ID.
Всичко се прави на едно място - речника `AFFILIATE` в `scripts/make_shop.py`:

```python
AFFILIATE = {
    "amazon_tag": "",       # Amazon.com  -> име-20
    "amazon_de_tag": "",    # Amazon.de   -> име-21
    "flipkart_affid": "",   # Flipkart    -> affid
    "ebay_campid": "",      # eBay Partner Network -> числов campid
    "aliexpress_link": "",  # https://s.click.aliexpress.com/e/_XXXX
}
```

След като ги попълниш:

```powershell
cd C:\FunPrintBridge
python scripts\make_shop.py     # пре-генерира shop страниците + показва кой линк е affiliate
git add -A; git commit -m "affiliate ids"; git push
```

Скриптът автоматично слага tracking параметъра и `rel="sponsored noopener nofollow"`.
Disclosure текстът вече е на страницата - не го махай (изисква се от Amazon/Flipkart).

---

## 1) Flipkart Affiliate - приоритет №1 (обявата на MX06 е оттам)

- **Къде:** <https://affiliate.flipkart.com/> → *Sign up / Login* (имейл + OTP код).
- **Какво искат:** профил на сайт/приложение или социален канал (YouTube/Instagram/TikTok/блог).
  Имай под ръка: линка към сайта `https://vladi500k.github.io/FunPrint/` и към GitHub репото.
- **Комисиони:** 6-12% според категорията (виж *Commissions* в менюто им).
- **Какво да ми дадеш:** **`affid`** (твоят affiliate ID от панела) → линковете стават
  `https://www.flipkart.com/.../p/itm...?affid=<ID>`.
- **Алтернатива (по-лесна за старт):** **EarnKaro** - поставяш линка на продукта и получаваш
  готов earning линк; тогава просто ми дай готовия линк и аз ще го сложа като `flipkart` URL.
- **Внимание:** плащанията на Flipkart Affiliate са ориентирани към Индия - провери в панела
  дали можеш да получаваш като не-индийски резидент (банка/PayPal). Ако не - ползвай EarnKaro.

## 2) Amazon Associates - US (`amazon_tag`) и/или EU (`amazon_de_tag`)

- **Къде:** <https://affiliate-program.amazon.com/> → избери държава. България **няма** локална
  програма → избери **Germany (amazon.de)** (или UK). Плащанията за EU програми са в EUR (SEPA).
- **Какво искат:** "qualifying website or mobile app" - подаваш нашия сайт
  `https://vladi500k.github.io/FunPrint/` (+ TikTok/Instagram ако имаш). Има и отделен
  *Influencer Program* за социални канали.
- **Какво да ми дадеш:** **Store/Tracking ID (tag)**: за US завършва на `-20` (напр. `vladi500k-20`),
  за DE/EU на `-21` (напр. `vladi500k-21`).
- **Важно правило:** трябва да направиш **първите 3 продажби в 180 дни**, иначе акаунтът се затваря
  (може да се кандидатстваш пак). Затова пускай линка веднага след одобрение.
- **Забранено:** affiliate линкове в имейли и PDF-и; собствената ти покупка през твоя линк не се брои.
- **Disclosure:** задължителен - вече е на страницата ("Affiliate disclosure").

## 3) eBay Partner Network (`ebay_campid`)

- **Къде:** <https://partnernetwork.ebay.com/> → *Sign Up*.
- **Какво да ми дадеш:** **`campid`** - числов campaign id (напр. `5338123456`).
- Скриптът сам добавя `&campid=<id>&customid=funprintbridge&toolid=10001&mkevt=1`.
- **Бележка:** "eBay Ambassador" е само за US/UK; основната EPN програма е глобална.

## 4) AliExpress Portals (`aliexpress_link`)

- **Къде:** <https://portals.aliexpress.com/> (вход с обикновен AliExpress акаунт).
- **Какво да ми дадеш:** готов **портален линк** от вида `https://s.click.aliexpress.com/e/_XXXX`
  (ако може - към търсенето "MX06 58mm thermal printer", за да води към списък, не към един продукт).
- Комисионите са най-ниски (3-9%), но трафикът от TikTok конвертира добре.

---

## Ред, който препоръчвам

1. **Flipkart** (или EarnKaro) - защото референтната обява е точно тази.
2. **Amazon.de** - за трафик от Европа/US; най-лесно одобрение с нашия сайт.
3. **AliExpress** - за импулсивни покупки от TikTok.
4. **eBay** - по избор (по-често употребявани бройки).

## Проверка след попълване

- `python scripts\make_shop.py` трябва да покаже `AFFILIATE` (не `plain`) за всеки магазин.
- Отвори `https://vladi500k.github.io/FunPrint/shop/` → линковете трябва да съдържат
  `tag=` / `affid=` / `campid=` и `rel="sponsored noopener nofollow"`
  (в Chrome: десен клик → *Inspect* върху бутона).
- Тестов клик: отвори линка в инкогнито прозорец и виж дали стигаш до продукта/търсенето.
- Направи си скрийншот от одобрението на всяка програма (за спорни случаи).

## Данъци / счетоводство (БГ)

- Приходите от чуждестранни партньорски програми се декларират в България (годишна данъчна
  декларация). Пазете справките от панелите (Amazon/Flipkart/EPN) - те са основанието.
- Amazon изплаща ~60 дни след края на месеца; Flipkart/EPN - според техния график.

## Митница / реалност

- Комисиона на 58 mm принтер (~€15-40) е обикновено **€1-4** на продажба → печалбата идва от
  обем (TikTok), не от единична продажба. Затова видеата и QR банерът са важни.
