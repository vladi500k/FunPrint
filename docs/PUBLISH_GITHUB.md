# Публикуване в GitHub (Publish to GitHub)

Repo-то е вече инициализирано локално (`C:\FunPrintBridge`, branch `main`).

## 1. Създай repo в GitHub
- Отвори https://github.com/new
- Repository name: `FunPrintBridge`
- Public, без README/license (те вече съществуват локално)
- Create repository

## 2. Свържи и качи (Push)
```powershell
cd C:\FunPrintBridge
git remote add origin https://github.com/<USER>/FunPrintBridge.git
git push -u origin main
```
При първи push ще се поиска вход в GitHub (browser/токен).

## 3. По желание - GitHub CLI
```powershell
winget install GitHub.cli
gh auth login
gh repo create FunPrintBridge --public --source . --push
```

## 4. След push (за discoverability)
- Settings -> About: Description:
  `Windows printing bridge for FunPrint MX06 / FunPrint Mini (58mm BLE thermal printer) - print from any Windows app, continuous/endless paper support`
- Topics: `mx06`, `funprint`, `funprint-mini`, `thermal-printer`, `ble`, `bluetooth`,
  `windows`, `printer-bridge`, `58mm`, `escpos`, `cat-printer`, `python`
- Добави снимки в `photos/` (printer-front.jpg и др.) и ги качи:
  ```powershell
  git add photos/
  git commit -m "docs: add printer photos"
  git push
  ```

## 5. Автор (ако желаеш собствено име вместо FunPrintBridge)
```powershell
git config user.name "Твоето име"
git config user.email "твоя@email"
git commit --amend --reset-author --no-edit
git push --force-with-lease
```
