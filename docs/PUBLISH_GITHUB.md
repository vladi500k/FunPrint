# Публикуване в GitHub (Publish to GitHub)

Repo-то е публикувано на **https://github.com/vladi500k/FunPrint**
(името `FunPrint` е избрано заради страницата: **https://vladi500k.github.io/FunPrint/**).

## Статус
- GitHub акаунт: `vladi500k` (`gh auth status` - логнат с `gh auth login`)
- Branch: `main`, origin = `https://github.com/vladi500k/FunPrint.git`
- GitHub Pages: Settings -> Pages -> Source: **Deploy from a branch**, Branch `main`, folder `/docs`
  (страницата е в `docs/index.html` + `docs/bg/index.html`)

## Проверки след публикуване
```powershell
gh repo view vladi500k/FunPrint --web
gh api repos/vladi500k/FunPrint/pages --jq .html_url
```
```powershell
# SEO / съдържание
curl.exe -sI https://vladi500k.github.io/FunPrint/
curl.exe -s  https://vladi500k.github.io/FunPrint/robots.txt
curl.exe -s  https://vladi500k.github.io/FunPrint/sitemap.xml
```

## Описание и topics (за discoverability)
```powershell
gh repo edit vladi500k/FunPrint `
  --description "Windows print bridge for FunPrint MX06 / FunPrint Mini (58 mm BLE thermal printer): print from any Windows app, endless paper, 384 dots, no phone app" `
  --homepage "https://vladi500k.github.io/FunPrint/"
```

Topics (макс. 20): `funprint-mx06`, `funprint-mini`, `funprint`, `mx06`, `cat-printer`,
`thermal-printer`, `thermal-printing`, `bluetooth-printer`, `ble`, `bluetooth-le`, `58mm`,
`384-dots`, `windows`, `printer-bridge`, `print-to-file`, `irfanview`, `python`, `pillow`,
`pymupdf`, `ghostscript`

## Снимки
Генерираните визуализации се правят с `python scripts\make_docs_images.py` (пише в `photos/` и
`docs/assets/img/`). Реалните снимки на принтера се добавят ръчно - виж `photos/README.md`.

## Автор на комитите
```powershell
git config user.name  "vladi500k"
git config user.email "vladi500k@users.noreply.github.com"
```

